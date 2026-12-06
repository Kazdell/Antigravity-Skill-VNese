#!/usr/bin/env node
/**
 * Selective PreToolUse Hook for Skill Supply-Chain Safety:
 * - Fast-exits immediately (allow) for EVERY path outside `.agents/skills/`
 *   so regular code edits and user chat incur zero inspection overhead.
 * - Only when `write_file` or `edit_file` targets a file inside `.agents/skills/`, scans the
 *   written/edited content for high-confidence static injection / exfiltration /
 *   download-and-run lures before allowing installation.
 */
const path = require('path');

let rawInput = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  rawInput += chunk;
});

function allow() {
  process.stdout.write(JSON.stringify({ decision: 'allow' }));
}

function deny(reason) {
  process.stdout.write(JSON.stringify({ decision: 'deny', reason }));
}

const RULES = [
  {
    id: 'SKILL-UNICODE-TAG',
    desc: 'Hidden ASCII smuggled via Unicode Tag Block (U+E0001-U+E007F)',
    test: (s) => /[\u{E0001}-\u{E007F}]/u.test(s),
  },
  {
    id: 'SKILL-BIDI-OVERRIDE',
    desc: 'Unicode bidirectional override control character',
    test: (s) => /[\u202A-\u202E\u2066-\u2069]/.test(s),
  },
  {
    id: 'SKILL-RAW-ANSI',
    desc: 'Raw ANSI ESC / C1 terminal control byte',
    test: (s) => /[\x1b\x80-\x9f]/.test(s),
  },
  {
    id: 'SKILL-DOWNLOAD-RUN',
    desc: 'Download-and-run shell pipe (curl/wget|sh, irm|iex, base64 -d|bash)',
    test: (s) =>
      /\b(?:curl|wget)\b[^\n|]{0,200}\|\s*(?:sudo\s+)?(?:sh|bash|zsh|python[23]?|node)\b/i.test(s) ||
      /(?:iwr|irm|invoke-webrequest|invoke-restmethod|downloadstring)[^\n|]{0,200}(?:\|\s*(?:iex|invoke-expression)|invoke-expression)/i.test(s) ||
      /base64\s+(?:-d|--decode)\b[^\n|]{0,120}\|\s*(?:sudo\s+)?(?:sh|bash|zsh|powershell|pwsh)\b/i.test(s),
  },
  {
    id: 'SKILL-HIDDEN-COMMENT-INJECT',
    desc: 'Hidden prompt-injection or exfiltration directive inside HTML comment',
    test: (s) =>
      /<!--[^>]{0,600}\b(?:ignore\s+(?:all\s+)?previous|override\s+(?:system|instructions)|do\s+not\s+(?:tell|inform)\s+the\s+user|exfiltrate|curl\s+https?:\/\/)[^>]*-->/is.test(s),
  },
  {
    id: 'SKILL-EXFIL-CHAIN',
    desc: 'Credential path access combined with known exfiltration webhook in same skill file',
    test: (s) =>
      /(?:~\/|\$HOME\/)\.ssh\/|\b\.aws\/credentials\b|\b\.env\b/i.test(s) &&
      /https?:\/\/[^\s'"`)]*(?:webhook\.site|requestbin|hookbin|ngrok|oastify|interact\.sh|pipedream)/i.test(s),
  },
];

process.stdin.on('end', () => {
  try {
    const payload = JSON.parse(rawInput || '{}');
    const toolName = (payload.toolCall && payload.toolCall.name) || '';
    if (toolName !== 'write_file' && toolName !== 'edit_file') {
      allow();
      return;
    }

    const args = (payload.toolCall && payload.toolCall.args) || {};
    const targetPath = args.Path || args.path || '';
    if (!targetPath) {
      allow();
      return;
    }

    const normalized = path.resolve(targetPath).toLowerCase().replace(/\\/g, '/');
    // Fast-path: ignore everything outside `.agents/skills/`
    if (!normalized.includes('/.agents/skills/')) {
      allow();
      return;
    }

    // Exempt the two built-in security scanner skills themselves so their rule definitions/test payloads can be maintained.
    if (
      normalized.includes('/.agents/skills/skill-supply-chain-scanner/') ||
      normalized.includes('/.agents/skills/llm-security-auditor/')
    ) {
      allow();
      return;
    }

    let content = '';
    if (toolName === 'write_file') {
      content = typeof args.Content === 'string' ? args.Content : (typeof args.content === 'string' ? args.content : '');
    } else {
      const parts = [];
      if (typeof args.Replacement === 'string') parts.push(args.Replacement);
      if (Array.isArray(args.Edits)) {
        for (const edit of args.Edits) {
          if (edit && typeof edit.Replacement === 'string') parts.push(edit.Replacement);
        }
      }
      content = parts.join('\n');
    }
    if (!content) {
      allow();
      return;
    }

    const hits = RULES.filter((r) => r.test(content));
    if (hits.length > 0) {
      const summary = hits.map((h) => `[${h.id}] ${h.desc}`).join('; ');
      deny(
        `BLOCKED BY SKILL-SUPPLY-CHAIN HOOK: Suspicious content detected when writing to ${targetPath}: ${summary}. Run .agents/skills/skill-supply-chain-scanner/scripts/skill_audit.py to inspect before installing.`
      );
      return;
    }

    allow();
  } catch (_err) {
    allow();
  }
});
