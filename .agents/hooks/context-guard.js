#!/usr/bin/env node
/**
 * Context Guard Hook (0-token local transcript inspector):
 * - Reads only the tail (~32 KB) of `transcriptPath` to inspect the latest `PLANNER_RESPONSE` token count.
 * - >= 150k tokens:
 *     - PreInvocation (turn start): renders a 0-token UI reminder (plus a one-time short note on debug prompts).
 *     - PreToolUse (run_command debug/build/test): prompts once via `decision: "ask"` recommending `/compact` or `/handover`.
 * - >= 180k tokens:
 *     - PreInvocation (turn start): halts cleanly before calling the model (`terminationBehavior: "terminate"`).
 * - Deduplicates via a per-conversation state file in `os.tmpdir()` so Global + Workspace hooks never double-trigger.
 */
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');

const WARN_DEBUG_TOKENS = 150000;
const HARD_STOP_TOKENS = 180000;
const RESET_UNDER_TOKENS = 135000;
const TAIL_BYTES = 32 * 1024;

const BYPASS_PROMPT_RE = /^\s*\/(compact|handover|status)\b/i;
const DEBUG_INTENT_RE = /\b(debug|fix|lỗi|error|bug|test|kiểm\s*thử|troubleshoot|trace|clippy|sonar|e2e|sửa\s*lỗi)\b/i;
const HEAVY_CMD_RE = /\b(cargo|clippy|rustc|pnpm|npm|yarn|npx|node|python|pytest|dotnet|go\s+(?:test|build|run)|mvn|gradlew|playwright|sonar|docker|tsc|vite|ctest|jest)\b/i;

let rawInput = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  rawInput += chunk;
});

function readLatestTokenUsage(transcriptPath) {
  if (!transcriptPath || !fs.existsSync(transcriptPath)) {
    return null;
  }
  const stat = fs.statSync(transcriptPath);
  if (!stat.size) return null;

  const start = Math.max(0, stat.size - TAIL_BYTES);
  const len = stat.size - start;
  const buf = Buffer.allocUnsafe(len);
  const fd = fs.openSync(transcriptPath, 'r');
  try {
    fs.readSync(fd, buf, 0, len, start);
  } finally {
    fs.closeSync(fd);
  }

  const lines = buf.toString('utf8').split(/\r?\n/);
  for (let i = lines.length - 1; i >= 0; i--) {
    const line = lines[i].trim();
    if (!line || !line.includes('"PLANNER_RESPONSE"')) continue;
    try {
      const row = JSON.parse(line);
      if (row && row.type === 'PLANNER_RESPONSE') {
        const input = Number(row.input_tokens || 0);
        const cache = Number(row.cache_read_tokens || 0);
        const stepIdx = Number(row.step_index || 0);
        return { total: input + cache, stepIdx };
      }
    } catch {
      // Ignore partial first line from tail slice or malformed JSON line.
    }
  }
  return null;
}

function getStatePath(conversationId) {
  const safe = String(conversationId || 'default').replace(/[^a-zA-Z0-9_-]/g, '_');
  return path.join(os.tmpdir(), `agy-context-guard-${safe}.json`);
}

function loadState(statePath, usage) {
  let state = {
    lastSeenStep: 0,
    uiNotified150: false,
    agentNotifiedDebug150: false,
    askedDebug150: false,
    blocked180AtStep: -1,
  };
  try {
    if (fs.existsSync(statePath)) {
      state = { ...state, ...JSON.parse(fs.readFileSync(statePath, 'utf8')) };
    }
  } catch {
    // Reset cleanly on corrupt state cache.
  }

  // Reset warnings automatically after `/compact` or transcript reset drops context below threshold.
  if (usage.stepIdx < state.lastSeenStep || usage.total < RESET_UNDER_TOKENS) {
    state = {
      lastSeenStep: usage.stepIdx,
      uiNotified150: false,
      agentNotifiedDebug150: false,
      askedDebug150: false,
      blocked180AtStep: -1,
    };
  } else {
    state.lastSeenStep = usage.stepIdx;
  }
  return state;
}

function saveState(statePath, state) {
  try {
    fs.writeFileSync(statePath, JSON.stringify(state), 'utf8');
  } catch {
    // Non-fatal if temp dir is read-only.
  }
}

function formatK(tokens) {
  return `${Math.round(tokens / 1000)}k`;
}

function handlePreInvocation(payload, usage, state, statePath) {
  if (Number(payload.invocationNum || 1) !== 1) {
    return {};
  }

  const kLabel = formatK(usage.total);
  const lastUserInput = String(payload.lastUserInput || '');
  const isDebugPrompt = DEBUG_INTENT_RE.test(lastUserInput);

  if (usage.total >= HARD_STOP_TOKENS) {
    if (state.blocked180AtStep === usage.stepIdx) {
      return {};
    }
    state.blocked180AtStep = usage.stepIdx;
    saveState(statePath, state);
    return {
      injectSteps: [
        {
          errorMessage: {
            userMessage: `🛑 Context đã đạt ~${kLabel} tokens (≥ 180k). Hãy chạy \`/compact\` hoặc \`/handover\` sang phiên mới trước khi tiếp tục để tránh cache miss nặng.`,
          },
        },
      ],
      terminationBehavior: 'terminate',
    };
  }

  if (usage.total >= WARN_DEBUG_TOKENS && (!state.uiNotified150 || (isDebugPrompt && !state.agentNotifiedDebug150))) {
    const sysMsg =
      isDebugPrompt && !state.agentNotifiedDebug150
        ? `Context is ~${kLabel} (>=150k) before debugging. Recommend /compact or /handover if multi-step debugging is needed.`
        : '';
    state.uiNotified150 = true;
    if (isDebugPrompt) {
      state.agentNotifiedDebug150 = true;
    }
    saveState(statePath, state);
    return {
      injectSteps: [
        {
          systemMessage: {
            systemMessage: sysMsg,
            metadata: {
              user_markdown: `⚠️ **Context đạt ~${kLabel} tokens (≥ 150k).** ${
                isDebugPrompt
                  ? 'Bạn chuẩn bị debug/test — nên chạy `/compact` hoặc `/handover` trước để tiết kiệm quota.'
                  : 'Cân nhắc `/compact` hoặc `/handover` trước khi chạy debug dài.'
              }`,
            },
          },
        },
      ],
    };
  }

  saveState(statePath, state);
  return {};
}

function handlePreToolUse(payload, usage, state, statePath) {
  const toolName = (payload.toolCall && payload.toolCall.name) || '';
  if (toolName !== 'run_command') {
    return { decision: 'allow' };
  }

  const cmd = String((payload.toolCall && payload.toolCall.args && payload.toolCall.args.CommandLine) || '');
  if (!HEAVY_CMD_RE.test(cmd)) {
    return { decision: 'allow' };
  }

  if (usage.total >= WARN_DEBUG_TOKENS && !state.askedDebug150) {
    state.askedDebug150 = true;
    saveState(statePath, state);
    const kLabel = formatK(usage.total);
    return {
      decision: 'ask',
      reason: `⚠️ Context đang ở ~${kLabel} tokens (≥ 150k) trước khi chạy lệnh build/test/debug. Khuyên dùng /compact hoặc /handover trước (chọn Allow để chạy tiếp).`,
    };
  }

  return { decision: 'allow' };
}

process.stdin.on('end', () => {
  try {
    const payload = JSON.parse(rawInput || '{}');
    const eventName = payload.hookEventName || '';
    const lastUserInput = String(payload.lastUserInput || '');

    if (BYPASS_PROMPT_RE.test(lastUserInput)) {
      process.stdout.write(JSON.stringify(eventName === 'PreToolUse' ? { decision: 'allow' } : {}));
      return;
    }

    const usage = readLatestTokenUsage(payload.transcriptPath);
    if (!usage) {
      process.stdout.write(JSON.stringify(eventName === 'PreToolUse' ? { decision: 'allow' } : {}));
      return;
    }

    const statePath = getStatePath(payload.conversationId);
    const state = loadState(statePath, usage);

    const result =
      eventName === 'PreToolUse'
        ? handlePreToolUse(payload, usage, state, statePath)
        : eventName === 'PreInvocation'
          ? handlePreInvocation(payload, usage, state, statePath)
          : {};

    process.stdout.write(JSON.stringify(result));
  } catch {
    process.stdout.write('{}');
  }
});
