#!/usr/bin/env node
/**
 * Workspace PreInvocation Intent Router Hook (0-token local trigger hint):
 * - Silent `{}` pass-through for non-matching prompts, explicit `/skill` commands,
 *   repeat invocations of the same user message, and Swarm workers / subagents.
 * - Matches high-confidence natural Vietnamese/English intents (e.g., "verify toàn bộ",
 *   "thiết kế UI/UX", "phân tích nghiệp vụ / viết PRD") and injects ONE concise
 *   1-line `[INTENT-ROUTER]` systemMessage hint per unique user prompt.
 */
'use strict';

const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');

const HEAD_BYTES = 16 * 1024;
const HEAD_MAX_LINES = 12;

const EXPLICIT_SLASH_RE = /^\s*\/(?!goal\b)[a-z0-9_-]+/i;

const ROUTES = [
  {
    id: 'HEXAGON_RELEASE_GATE',
    re: /(?:cham diem|danh gia|kiem duyet).{0,25}(?:6 truc|sau truc|phat hanh|truoc khi ban|mo ban|san sang phat hanh)|\b(?:release[- ]?gate|hexagon[- ]?(?:release[- ]?)?gate|hexagon radar|octagon(?: radar| gate)?)\b|(?:cham|danh gia|kiem tra|audit).{0,25}(?:8 truc|tam truc|\bavailability\b|\breliability\b|\bscalability\b|\bmaintainability\b|\bobservability\b|do hieu nang)|bieu do.{0,25}(?:luc giac|6 truc|chat luong app|danh gia app)|san sang phat hanh chua/i,
    hint: 'Load `.agents/skills/quality-gate/SKILL.md` (mode: `release`/`--nfr` 8-pillar Octagon Gate + 5 parallel Goldfish non-forked Swarm workers + perf_probe.py, floor >=7.5; Read-Only unless fix requested).',
  },
  {
    id: 'QUALITY_GATE',
    re: /(?:verify|check|kiem tra|ra soat|duyet).{0,40}(?:toan bo|tat ca|het\b|tong the|truoc khi commit|truoc khi merge|lan cuoi)|tong kiem tra|\bquality[- ]?gate\b|(?:shrink|audit).{0,30}(?:sonar|sonarqube)/i,
    hint: 'Load `.agents/skills/quality-gate/SKILL.md` (shrink->audit[Goldfish Swarm default]->Sonar+slop; Read-Only unless fix requested).',
  },
  {
    id: 'MASTER_E2E',
    re: /(?:lam|xay|build|trien khai).{0,25}(?:tron goi|tu dau den cuoi|end[- ]?to[- ]?end)/i,
    hint: 'Load `.agents/skills/master/SKILL.md` (ba/ui-design -> plan -> orchestrate/create -> quality-gate).',
  },
  {
    id: 'UI_EVALUATOR',
    re: /(?:cham diem|danh gia|review|so sanh|kiem dinh).{0,30}(?:doc lap.{0,15})?(?:\bui\b|\bux\b|giao dien|thi giac|man hinh)|\bui[- ]?evaluator\b/i,
    hint: 'Load `.agents/skills/ui-evaluator/SKILL.md` (independent Goldfish pixel-only UI judge, 0-10 + ceiling caps via ui_score.py; Read-Only).',
  },
  {
    id: 'UI_DESIGN',
    re: /(?:thiet ke|dung|lam dep|cai tao|redesign|polish|critique|distill|chong.{0,12}slop).{0,40}(?:\bui\b|\bux\b|giao dien|man hinh|landing|dashboard|design system)|\banti[- ]?slop\b|\bdesign\.md\b/i,
    hint: 'Load `.agents/skills/ui-design/SKILL.md` (keep Frozen DS > DESIGN.md > /ui-design).',
  },
  {
    id: 'FE_ENGINEERING',
    re: /(?:toi uu|refactor|audit|kiem tra).{0,35}(?:\breact\b|\bnext\.?js\b|\btailwind\b|\brsc\b|bundle|\bfe\b|frontend|web perf|\ba11y\b|component)/i,
    hint: 'Load `.agents/skills/frontend-engineering/SKILL.md` (`react|tailwind|audit`).',
  },
  {
    id: 'BUSINESS_ANALYSIS',
    re: /\b(?:lam ba|business analyst|phan tich nghiep vu|viet prd|viet brd|viet srs|use ?case|bpmn|user stor(?:y|ies)|acceptance criteria|gherkin|delta spec|khao sat yeu cau|dac ta nghiep vu)\b/i,
    hint: 'Load `.agents/rules/business-analysis.md` + `.agents/skills/ba/SKILL.md` (`elicit|bpmn|jtbd|uxr|prd|usecase|story|delta`).',
  },
  {
    id: 'GOLDFISH_REVIEW',
    re: /\bgoldfish\b|(?:\breview\b|phan bien|kiem dinh|cham).{0,25}(?:doc lap|khach quan|chong tu khen|fresh[- ]?eyes|adversarial)|\begm[- ]?review\b/i,
    hint: 'Load `.agents/skills/audit/SKILL.md` (mode: `goldfish` fresh-eyes non-forked Native Swarm Read-Only; or `/egm-review` for full 5-stage design doc).',
  },
  {
    id: 'MR_SECURITY_AUDIT',
    re: /(?:review|duyet)\s+(?:pr|mr|pull request|merge request|diff|code)\b|\b(?:owasp|cwe|quet bao mat|audit security|kiem toan bao mat)\b/i,
    hint: 'Load `.agents/skills/audit/SKILL.md` (Goldfish non-forked Native Swarm default; mr/security = Read-Only).',
  },
  {
    id: 'SHRINK_PRUNE',
    re: /(?:don|xoa|tia|quet).{0,30}(?:dead code|code thua|file thua|unused dep|code clone|code rac)|\bcan build\b|giam dung luong (?:build|bundle)/i,
    hint: 'Load `.agents/skills/shrink/SKILL.md` (scan/weigh Read-Only; cut/fix test-locked).',
  },
  {
    id: 'DEBUG_FIX',
    re: /(?:fix|sua|debug|trace|dieu tra).{0,30}(?:\bbug\b|\bloi\b|\bcrash\b|exception|stack ?trace|khong chay|bi hong)/i,
    hint: 'Load `.agents/rules/debug.md` + `.agents/skills/debug/SKILL.md` (Sherlock <=3 files, 3-strike stop).',
  },
  {
    id: 'PLAN_ARCH',
    re: /\b(?:lap ke hoach|len plan|thiet ke kien truc|architecture plan|chia wbs)\b/i,
    hint: 'Load `.agents/rules/planning-architect.md` + `.agents/skills/plan/SKILL.md` (Collision Filter + <50L WBS).',
  },
  {
    id: 'QA_LIVE_TEST',
    re: /\b(?:test web|quet man hinh|check trang trang|playwright sweep|uat web|live qa)\b/i,
    hint: 'Load `.agents/skills/qa-live-testing/SKILL.md` (`sweep` Playwright-first before browser subagent).',
  },
  {
    id: 'UNIT_TEST',
    re: /(?:viet|chay|them|bo sung).{0,25}(?:unit test|integration test|scoped test|test case|bo test)\b/i,
    hint: 'Load `.agents/skills/test/SKILL.md` (scoped tests + test-count lock).',
  },
  {
    id: 'RULE_SKILL_AUDIT',
    re: /(?:kiem toan|audit|toi uu|ra soat|them|tao|viet|chuan hoa|gop|dong bo).{0,35}(?:rule|skill|agents\.md|hooks\.json)/i,
    hint: 'Load `.agents/skills/agent-rule-auditor/SKILL.md` (`audit` Read-Only / `add|optimize|sync` + `skill_lint.py`).',
  },
  {
    id: 'DIAGRAM_DESIGN',
    re: /(?:ve|tao|thiet ke|redraw|chuyen).{0,25}(?:so do|diagram|svg|flowchart|sequence|er diagram|architecture diagram|sankey|wardley|swimlane)|\b(?:diagram[- ]?design|redraw mermaid|import drawio)\b/i,
    hint: 'Load `.agents/skills/diagram-design/SKILL.md` (54 editorial HTML+SVG types; verify with self_check.py & verify_geometry.py).',
  },
  {
    id: 'GRAPHIFY_GRAPH',
    re: /\bgraphify\b|(?:do thi|knowledge graph|call graph|blast radius|import cycles|god nodes).{0,25}(?:code|repo|codebase|du an)?/i,
    hint: 'Load `.agents/skills/graphify/SKILL.md` (prefer local MCP `graphify` tools or AST CLI `graphify update .`).',
  },
  {
    id: 'HANDOVER',
    re: /\b(?:ban giao phien|dong goi ban giao|ket phien|handover)\b/i,
    hint: 'Load `.agents/skills/handover/SKILL.md`.',
  },
];

function stripVietnameseDiacritics(text) {
  return String(text || '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
}

function getStatePath(conversationId) {
  const safe = String(conversationId || 'default').replace(/[^a-zA-Z0-9_-]/g, '_');
  return path.join(os.tmpdir(), `agy-intent-router-${safe}.json`);
}

function loadState(statePath) {
  try {
    if (fs.existsSync(statePath)) {
      return JSON.parse(fs.readFileSync(statePath, 'utf8')) || {};
    }
  } catch {
    // Ignore corrupt or missing state file; start fresh.
  }
  return {};
}

function saveState(statePath, state) {
  try {
    fs.writeFileSync(statePath, JSON.stringify(state), 'utf8');
  } catch {
    // Non-fatal: tmp write failure should never block model invocation.
  }
}

function isWorkerTranscript(transcriptPath) {
  if (!transcriptPath || !fs.existsSync(transcriptPath)) {
    return false;
  }
  try {
    const stat = fs.statSync(transcriptPath);
    if (!stat.size) return false;
    const len = Math.min(stat.size, HEAD_BYTES);
    const buf = Buffer.allocUnsafe(len);
    const fd = fs.openSync(transcriptPath, 'r');
    let text = '';
    try {
      const n = fs.readSync(fd, buf, 0, len, 0);
      text = buf.subarray(0, n).toString('utf8');
    } finally {
      fs.closeSync(fd);
    }
    const lines = text.split(/\r?\n/);
    let sawSystemHead = false;
    let inspected = 0;
    for (let i = 0; i < lines.length && inspected < HEAD_MAX_LINES; i++) {
      const line = lines[i].trim();
      if (!line) continue;
      let row;
      try {
        row = JSON.parse(line);
      } catch {
        break;
      }
      inspected++;
      const src = String(row.source || '').toUpperCase();
      const type = String(row.type || '').toUpperCase();
      if (type === 'USER_INPUT' || src === 'USER_EXPLICIT' || src === 'USER') {
        return false;
      }
      if (type === 'SYSTEM_MESSAGE' || src === 'SYSTEM') {
        sawSystemHead = true;
      }
    }
    return sawSystemHead;
  } catch {
    return false;
  }
}

function matchRoutes(rawPrompt) {
  const prompt = String(rawPrompt || '').trim();
  if (!prompt || prompt.length < 4 || EXPLICIT_SLASH_RE.test(prompt)) {
    return [];
  }
  const normalized = stripVietnameseDiacritics(prompt.replace(/^\s*\/goal\b/i, '').trim());
  const matched = [];
  for (const route of ROUTES) {
    if (route.re.test(normalized)) {
      // HEXAGON_RELEASE_GATE subsumes QUALITY_GATE/MR_SECURITY_AUDIT/SHRINK_PRUNE;
      // QUALITY_GATE subsumes MR_SECURITY_AUDIT/SHRINK_PRUNE; MASTER_E2E subsumes PLAN_ARCH
      if (
        ((route.id === 'QUALITY_GATE' ||
          route.id === 'MR_SECURITY_AUDIT' ||
          route.id === 'SHRINK_PRUNE') &&
          matched.some((m) => m.id === 'HEXAGON_RELEASE_GATE')) ||
        ((route.id === 'MR_SECURITY_AUDIT' || route.id === 'SHRINK_PRUNE') &&
          matched.some((m) => m.id === 'QUALITY_GATE')) ||
        (route.id === 'MR_SECURITY_AUDIT' && matched.some((m) => m.id === 'GOLDFISH_REVIEW')) ||
        (route.id === 'PLAN_ARCH' && matched.some((m) => m.id === 'MASTER_E2E')) ||
        (route.id === 'UI_DESIGN' && matched.some((m) => m.id === 'UI_EVALUATOR'))
      ) {
        continue;
      }
      matched.push(route);
      if (matched.length >= 2) break;
    }
  }
  return matched;
}

function evaluatePayload(payload) {
  if (!payload || typeof payload !== 'object') {
    return {};
  }
  if (payload.hookEventName && payload.hookEventName !== 'PreInvocation') {
    return {};
  }
  const lastUserInput = typeof payload.lastUserInput === 'string' ? payload.lastUserInput : '';
  if (!lastUserInput.trim()) {
    return {};
  }

  const statePath = getStatePath(payload.conversationId);
  const state = loadState(statePath);

  if (typeof state.isWorker !== 'boolean') {
    state.isWorker = isWorkerTranscript(payload.transcriptPath);
  }
  if (state.isWorker) {
    saveState(statePath, state);
    return {};
  }

  const promptHash = crypto.createHash('sha1').update(lastUserInput).digest('hex');
  if (state.lastPromptHash === promptHash) {
    return {};
  }
  state.lastPromptHash = promptHash;
  saveState(statePath, state);

  const matched = matchRoutes(lastUserInput);
  if (matched.length === 0) {
    return {};
  }

  const msg = `[INTENT-ROUTER] ${matched.map((m) => m.hint).join(' | ')}`;
  return {
    injectSteps: [
      {
        systemMessage: {
          systemMessage: msg,
        },
      },
    ],
  };
}

if (require.main === module) {
  let rawInput = '';
  process.stdin.setEncoding('utf8');
  process.stdin.on('data', (chunk) => {
    rawInput += chunk;
  });
  process.stdin.on('end', () => {
    try {
      const payload = JSON.parse(rawInput || '{}');
      process.stdout.write(JSON.stringify(evaluatePayload(payload)));
    } catch {
      process.stdout.write('{}');
    }
  });
}

module.exports = { evaluatePayload, matchRoutes, stripVietnameseDiacritics };
