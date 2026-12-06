#!/usr/bin/env node
/**
 * Context Guard Hook (0-token local transcript inspector):
 * - Separates Main User Sessions from Swarm Workers / Subagents via cached ~8 KB head check.
 * - Main Session (!isWorker): >100k show ctx / 150k soft warn / 250k hard-stop (`terminate`) & `run_command` `ask`.
 * - Worker / Subagent (isWorker):
 *     - Default/Gemini 4 workers: 200k Diet -> 260k Wrap-up -> 300k Grace (2 turns) -> 350k Kill;
 *       explicit 200k-capped models (`claude`): 145k Diet -> 165k Wrap-up -> 180k Grace -> 210k Kill.
 *     - Enforces `read_file` span hygiene (800 lines / 45 KB default; 450 lines / 24 KB in Diet >=200k).
 *     - Never returns `decision: "ask"` for workers; uses 2 handover grace turns at hard-stop where
 *       messaging tools stay `allow` and heavy tools are `deny` before hard `terminate`.
 */
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');

const MAIN_SHOW_CONTEXT_TOKENS = 100000;
const MAIN_WARN_TOKENS = 150000;
const MAIN_HARD_STOP_TOKENS = 250000;
const MAIN_RESET_UNDER_TOKENS = 135000;

const WORKER_MAX_GRACE_TURNS = 2;
const WORKER_DEFAULT_MAX_READ_LINES = 800;
const WORKER_DIET_MAX_READ_LINES = 450;
const WORKER_DEFAULT_MAX_UNBOUNDED_BYTES = 45 * 1024;
const WORKER_DIET_MAX_UNBOUNDED_BYTES = 24 * 1024;
const WORKER_DIET_READ_START_TOKENS = 200000;

const HEAD_BYTES = 16 * 1024;
const HEAD_MAX_LINES = 15;
const TAIL_BYTES = 32 * 1024;
const TAIL_FALLBACK_BYTES = 256 * 1024;

const BYPASS_PROMPT_RE = /^\s*\/(compact|handover|status)\b/i;
const DEBUG_INTENT_RE = /\b(debug|fix|lỗi|error|bug|test|kiểm\s*thử|troubleshoot|trace|clippy|sonar|e2e|sửa\s*lỗi)\b/i;
const HEAVY_CMD_RE = /\b(cargo|clippy|rustc|pnpm|npm|yarn|npx|node|python|pytest|dotnet|go\s+(?:test|build|run)|mvn|gradlew|playwright|sonar|docker|tsc|vite|ctest|jest)\b/i;
const MODEL_200K_CAP_RE = /claude/i;
const NON_TEXT_EXT_RE = /\.(png|jpe?g|webp|gif|bmp|pdf|mp3|wav|mp4|webm)$/i;
const SWARM_HEAD_RE = /\[swarm\]|board message|post_message|read_board/i;

const WORKER_PASS_TOOLS = new Set([
  'post_message',
  'send_message',
  'read_board',
  'swarm_wait',
  'update_steps',
  'update_focus',
]);
const WORKER_HEAVY_TOOLS = new Set([
  'run_command',
  'read_file',
  'write_file',
  'edit_file',
  'invoke_subagent',
  'run_workflow',
  'search_web',
]);

function isHeavyWorkerTool(toolName) {
  return WORKER_HEAVY_TOOLS.has(toolName) || toolName.startsWith('mcp_');
}

let rawInput = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  rawInput += chunk;
});

function readSlice(filePath, start, len) {
  const buf = Buffer.allocUnsafe(len);
  const fd = fs.openSync(filePath, 'r');
  try {
    const bytesRead = fs.readSync(fd, buf, 0, len, start);
    return buf.subarray(0, bytesRead).toString('utf8');
  } finally {
    fs.closeSync(fd);
  }
}

function scanTailForUsage(transcriptPath, fileSize, windowBytes) {
  const start = Math.max(0, fileSize - windowBytes);
  const lines = readSlice(transcriptPath, start, fileSize - start).split(/\r?\n/);
  let sawCheckpointAfterPlanner = false;
  for (let i = lines.length - 1; i >= 0; i--) {
    const line = lines[i].trim();
    if (!line) continue;
    if (line.includes('"CHECKPOINT"')) {
      try {
        const row = JSON.parse(line);
        if (row && row.type === 'CHECKPOINT') {
          sawCheckpointAfterPlanner = true;
          continue;
        }
      } catch {
        // Ignore partial first line or malformed JSON.
      }
    }
    if (!line.includes('"PLANNER_RESPONSE"')) continue;
    try {
      const row = JSON.parse(line);
      if (row && row.type === 'PLANNER_RESPONSE') {
        const input = Number(row.input_tokens || 0);
        const cache = Number(row.cache_read_tokens || 0);
        const output = Number(row.output_tokens || 0);
        const stepIdx = Number(row.step_index || 0);
        const model = String(row.model || '');
        const hasToolCalls = Array.isArray(row.tool_calls) && row.tool_calls.length > 0;
        return {
          total: sawCheckpointAfterPlanner ? 0 : input + cache,
          output: sawCheckpointAfterPlanner ? 0 : output,
          stepIdx,
          model,
          hasToolCalls,
        };
      }
    } catch {
      // Ignore partial first line from tail slice or malformed JSON line.
    }
  }
  return null;
}

function readLatestTokenUsage(transcriptPath) {
  if (!transcriptPath || !fs.existsSync(transcriptPath)) {
    return null;
  }
  const stat = fs.statSync(transcriptPath);
  if (!stat.size) return null;

  const fast = scanTailForUsage(transcriptPath, stat.size, TAIL_BYTES);
  if (fast || stat.size <= TAIL_BYTES) {
    return fast;
  }
  return scanTailForUsage(transcriptPath, stat.size, TAIL_FALLBACK_BYTES);
}

function detectWorkerProfileFromHead(transcriptPath) {
  if (!transcriptPath || !fs.existsSync(transcriptPath)) {
    return null;
  }
  const stat = fs.statSync(transcriptPath);
  if (!stat.size) return null;

  const lines = readSlice(transcriptPath, 0, Math.min(stat.size, HEAD_BYTES)).split(/\r?\n/);
  let sawSystemHead = false;
  let workerKind = null;
  let inspected = 0;

  for (let i = 0; i < lines.length && inspected < HEAD_MAX_LINES; i++) {
    const line = lines[i].trim();
    if (!line) continue;
    try {
      const row = JSON.parse(line);
      inspected++;
      const src = String(row.source || '').toUpperCase();
      const type = String(row.type || '').toUpperCase();
      if (type === 'USER_INPUT' || src === 'USER_EXPLICIT' || src === 'USER') {
        return { isWorker: false, workerKind: null };
      }
      if (type === 'SYSTEM_MESSAGE' || src === 'SYSTEM') {
        sawSystemHead = true;
        if (!workerKind && SWARM_HEAD_RE.test(line)) {
          workerKind = 'swarm';
        }
      }
    } catch {
      // Truncated tail of 16 KB slice; stop parsing safely.
      break;
    }
  }
  return sawSystemHead ? { isWorker: true, workerKind: workerKind || 'subagent' } : null;
}

function getThresholds(isWorker, modelName) {
  if (!isWorker) {
    return {
      dietWarnTokens: MAIN_WARN_TOKENS,
      wrapUpTokens: null,
      hardStopTokens: MAIN_HARD_STOP_TOKENS,
      absoluteKillTokens: MAIN_HARD_STOP_TOKENS,
      resetUnderTokens: MAIN_RESET_UNDER_TOKENS,
    };
  }
  if (MODEL_200K_CAP_RE.test(String(modelName || ''))) {
    return {
      dietWarnTokens: 145000,
      wrapUpTokens: 165000,
      hardStopTokens: 180000,
      absoluteKillTokens: 210000,
      resetUnderTokens: 120000,
    };
  }
  return {
    dietWarnTokens: 200000,
    wrapUpTokens: 260000,
    hardStopTokens: 300000,
    absoluteKillTokens: 350000,
    resetUnderTokens: 150000,
  };
}

function getStatePath(conversationId) {
  const safe = String(conversationId || 'default').replace(/[^a-zA-Z0-9_-]/g, '_');
  return path.join(os.tmpdir(), `agy-context-guard-${safe}.json`);
}

function createFreshCounters(stepIdx, isWorker, workerKind) {
  return {
    lastSeenStep: stepIdx,
    isWorker: typeof isWorker === 'boolean' ? isWorker : null,
    workerKind: workerKind || null,
    uiNotified150: false,
    agentNotifiedDebug150: false,
    askedDebug150: false,
    dietNotified: false,
    wrapUpNotified: false,
    graceTurnsUsed: 0,
    lastPreInvocationKey: null,
    lastTerminatedTurnKey: null,
    lastHardStopErrorStep: -1,
    lastHardStopPrompt: null,
    lastHardStopAt: 0,
  };
}

function loadState(statePath, usage, transcriptPath, modelName) {
  let state = createFreshCounters(0, null, null);
  try {
    if (fs.existsSync(statePath)) {
      state = { ...state, ...JSON.parse(fs.readFileSync(statePath, 'utf8')) };
    }
  } catch {
    // Reset cleanly on corrupt state cache.
  }

  if (typeof state.isWorker !== 'boolean' || (state.isWorker && !state.workerKind)) {
    const detected = detectWorkerProfileFromHead(transcriptPath);
    if (detected && typeof detected.isWorker === 'boolean') {
      state.isWorker = detected.isWorker;
      state.workerKind = detected.workerKind;
    }
  }

  const limits = getThresholds(Boolean(state.isWorker), modelName);
  if (usage.stepIdx < state.lastSeenStep) {
    state = createFreshCounters(usage.stepIdx, state.isWorker, state.workerKind);
  } else if (usage.total < limits.resetUnderTokens) {
    const prevPreKey = state.lastPreInvocationKey;
    state = createFreshCounters(usage.stepIdx, state.isWorker, state.workerKind);
    state.lastPreInvocationKey = prevPreKey;
  } else {
    state.lastSeenStep = usage.stepIdx;
  }

  return { state, limits };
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

function makeSystemStep(sysMsg, userMarkdown) {
  const body = { systemMessage: sysMsg };
  if (userMarkdown) {
    body.metadata = { user_markdown: userMarkdown };
  }
  return { systemMessage: body };
}

function getPreInvocationTurnKey(payload, usage) {
  if (payload && payload.initialNumSteps !== undefined && payload.initialNumSteps !== null) {
    return `${Number(payload.initialNumSteps)}:${Number(payload.invocationNum || 1)}:${usage.stepIdx}`;
  }
  return null;
}

function buildTerminateResult(usage, state, statePath, turnKey, lastUserInput, userMessage) {
  if (turnKey && state.lastTerminatedTurnKey === turnKey) {
    return {};
  }
  const now = Date.now();
  const promptKey = String(lastUserInput || '').trim();
  const sameStep = state.lastHardStopErrorStep === usage.stepIdx;
  const isDuplicateRetry =
    sameStep && (promptKey === state.lastHardStopPrompt || now - Number(state.lastHardStopAt || 0) < 10000);

  if (turnKey) {
    state.lastTerminatedTurnKey = turnKey;
  }
  if (isDuplicateRetry) {
    saveState(statePath, state);
    return { terminationBehavior: 'terminate' };
  }

  state.lastHardStopErrorStep = usage.stepIdx;
  state.lastHardStopPrompt = promptKey;
  state.lastHardStopAt = now;
  saveState(statePath, state);
  return {
    injectSteps: [{ errorMessage: { userMessage } }],
    terminationBehavior: 'terminate',
  };
}

function handleMainPreInvocation(payload, usage, state, statePath, limits, turnKey) {
  const kLabel = formatK(usage.total);
  const lastUserInput = String(payload.lastUserInput || '');
  const isDebugPrompt = DEBUG_INTENT_RE.test(lastUserInput);

  if (usage.total >= limits.hardStopTokens) {
    return buildTerminateResult(
      usage,
      state,
      statePath,
      turnKey,
      lastUserInput,
      `🛑 Context ${kLabel} (≥ ${formatK(limits.hardStopTokens)}) — need /compact or /handover.`
    );
  }

  if (turnKey && state.lastPreInvocationKey === turnKey) {
    return {};
  }

  const usedTokens = usage.total > 0 ? usage.total + (usage.output || 0) : 0;
  if (usedTokens <= MAIN_SHOW_CONTEXT_TOKENS && usage.total <= MAIN_SHOW_CONTEXT_TOKENS) {
    if (turnKey) {
      state.lastPreInvocationKey = turnKey;
    }
    saveState(statePath, state);
    return {};
  }

  const usedK = formatK(usedTokens);
  const needWarn = usedTokens >= limits.dietWarnTokens || usage.total >= limits.dietWarnTokens;
  const notifyModelDebug =
    usage.total >= limits.dietWarnTokens && isDebugPrompt && !state.agentNotifiedDebug150;
  const footerText = needWarn
    ? `context used: ${usedK} — need compact or handover`
    : `context used: ${usedK}`;
  const ctxTag = needWarn
    ? notifyModelDebug
      ? `[ctx:${usedK}|warn | end final reply with: ${footerText}] Recommend /compact or /handover before debugging.`
      : `[ctx:${usedK}|warn | end final reply with: ${footerText}]`
    : `[ctx:${usedK} | end final reply with: ${footerText}]`;

  if (usage.total >= limits.dietWarnTokens) {
    state.uiNotified150 = true;
    if (isDebugPrompt) {
      state.agentNotifiedDebug150 = true;
    }
  }
  if (turnKey) {
    state.lastPreInvocationKey = turnKey;
  }
  saveState(statePath, state);
  return {
    injectSteps: [makeSystemStep(ctxTag)],
  };
}

function getWorkerHandoverChannelText(workerKind) {
  if (workerKind === 'subagent') {
    return 'send_message to your parent agent with a concise final report / [handover] (files edited, exact remaining step + file:line)';
  }
  return 'post_message on the board with @coordinator [handover] (files edited, exact remaining step + file:line) or your final completion tag (e.g. @verifier [done] / @coordinator [verify-done])';
}

function handleWorkerPreInvocation(payload, usage, state, statePath, limits, turnKey) {
  const kLabel = formatK(usage.total);
  const hardK = formatK(limits.hardStopTokens);
  const isSubagent = state.workerKind === 'subagent';

  if (usage.total >= limits.hardStopTokens) {
    if (state.graceTurnsUsed >= WORKER_MAX_GRACE_TURNS || usage.total >= limits.absoluteKillTokens) {
      const killMsg = isSubagent
        ? `🛑 Subagent đã hết grace turns hoặc vượt ngưỡng an toàn (~${kLabel} tokens). Agent chính nên đóng subagent này và khởi tạo nhánh mới nếu cần.`
        : `🛑 Worker đã hết grace turns hoặc vượt ngưỡng an toàn (~${kLabel} tokens). Coordinator cần kill worker này và tạo worker mới sạch context.`;
      return buildTerminateResult(usage, state, statePath, turnKey, payload.lastUserInput, killMsg);
    }

    if (turnKey && state.lastPreInvocationKey === turnKey) {
      return {};
    }

    state.graceTurnsUsed += 1;
    if (turnKey) state.lastPreInvocationKey = turnKey;
    saveState(statePath, state);
    return {
      injectSteps: [
        makeSystemStep(
          `CRITICAL CONTEXT LIMIT (~${kLabel} >= ${hardK}, grace turn ${state.graceTurnsUsed}/${WORKER_MAX_GRACE_TURNS}): Do NOT call read_file, write_file, edit_file, run_command, search_web, invoke_subagent, or MCP tools (they will be denied). Immediately call ${getWorkerHandoverChannelText(state.workerKind)}, then stop.`
        ),
      ],
    };
  }

  if (turnKey && state.lastPreInvocationKey === turnKey) {
    return {};
  }

  if (limits.wrapUpTokens && usage.total >= limits.wrapUpTokens && !state.wrapUpNotified) {
    state.wrapUpNotified = true;
    state.dietNotified = true;
    if (turnKey) state.lastPreInvocationKey = turnKey;
    saveState(statePath, state);
    const wrapTarget = isSubagent
      ? 'send_message your final report / [handover] to the parent agent'
      : 'post your final board status or @coordinator [handover]';
    return {
      injectSteps: [
        makeSystemStep(
          `Context is ~${kLabel} (>=${formatK(limits.wrapUpTokens)}, hard handover at ${hardK}). Stop reading new files; finish your current atomic edit cleanly and ${wrapTarget} within 1-2 turns.`
        ),
      ],
    };
  }

  if (usage.total >= limits.dietWarnTokens && !state.dietNotified) {
    state.dietNotified = true;
    if (turnKey) state.lastPreInvocationKey = turnKey;
    saveState(statePath, state);
    return {
      injectSteps: [
        makeSystemStep(
          `Context diet mode (~${kLabel} >= ${formatK(limits.dietWarnTokens)}, hard handover at ${hardK}): Continue finishing your assigned work directly — do NOT hand over early unless you hit ${hardK}. Stop reading huge files; use Select-String/rg first and keep read_file slices <= ${WORKER_DIET_MAX_READ_LINES} lines.`
        ),
      ],
    };
  }

  saveState(statePath, state);
  return {};
}

function handlePreInvocation(payload, usage, state, statePath, limits) {
  const turnKey = getPreInvocationTurnKey(payload, usage);
  if (state.isWorker) {
    if (Number(payload.invocationNum || 1) !== 1) {
      return {};
    }
    return handleWorkerPreInvocation(payload, usage, state, statePath, limits, turnKey);
  }
  return handleMainPreInvocation(payload, usage, state, statePath, limits, turnKey);
}

function checkWorkerReadBudget(args, usage) {
  const rawPath = String((args && args.Path) || '').replace(/^"|"$/g, '').trim();
  if (!rawPath || NON_TEXT_EXT_RE.test(rawPath)) {
    return null;
  }
  const inDietMode = usage.total >= WORKER_DIET_READ_START_TOKENS;
  const maxLines = inDietMode ? WORKER_DIET_MAX_READ_LINES : WORKER_DEFAULT_MAX_READ_LINES;
  const maxBytes = inDietMode ? WORKER_DIET_MAX_UNBOUNDED_BYTES : WORKER_DEFAULT_MAX_UNBOUNDED_BYTES;

  const startLine = Number((args && args.StartLine) || 0);
  const endLine = Number((args && args.EndLine) || 0);
  if (endLine > 0) {
    const span = endLine - (startLine > 0 ? startLine : 1) + 1;
    if (span > maxLines) {
      return `⛔ Worker read_file vượt giới hạn ${maxLines} dòng/lát cắt (yêu cầu ${span} dòng ở mức ~${formatK(usage.total)} tokens). Dùng Select-String/rg tìm đúng dòng rồi đọc lát cắt <= ${maxLines} dòng.`;
    }
    return null;
  }

  try {
    const stat = fs.statSync(rawPath);
    if (stat.isFile() && stat.size > maxBytes) {
      const kb = Math.round(stat.size / 1024);
      return `⛔ Worker read_file bỏ trống StartLine/EndLine trên file ${kb} KB (> ${Math.round(maxBytes / 1024)} KB) ở mức ~${formatK(usage.total)} tokens. Dùng Select-String/rg định vị trước rồi truyền StartLine/EndLine <= ${maxLines} dòng.`;
    }
  } catch {
    // Missing or inaccessible file: let built-in read_file report its normal error.
  }
  return null;
}

function handlePreToolUse(payload, usage, state, statePath, limits) {
  const toolCall = payload.toolCall || {};
  const toolName = String(toolCall.name || '');

  if (state.isWorker) {
    if (WORKER_PASS_TOOLS.has(toolName)) {
      return { decision: 'allow' };
    }
    if (usage.total >= limits.hardStopTokens && isHeavyWorkerTool(toolName)) {
      const kLabel = formatK(usage.total);
      const handoverMsg =
        state.workerKind === 'subagent'
          ? 'hãy gọi send_message NGAY để trả báo cáo cuối / [handover] cho agent chính.'
          : 'hãy gọi post_message trên board NGAY để gửi @coordinator [handover] (tóm tắt file đã sửa + bước kế tiếp) hoặc trạng thái hoàn tất.';
      return {
        decision: 'deny',
        reason: `⛔ Worker đã chạm ngưỡng cứng (~${kLabel} >= ${formatK(limits.hardStopTokens)}). Tool '${toolName}' bị khóa để giữ lượt bàn giao: ${handoverMsg}`,
      };
    }
    if (toolName === 'read_file') {
      const denyReason = checkWorkerReadBudget(toolCall.args, usage);
      if (denyReason) {
        return { decision: 'deny', reason: denyReason };
      }
    }
    return { decision: 'allow' };
  }

  if (toolName !== 'run_command') {
    return { decision: 'allow' };
  }

  const cmd = String((toolCall.args && toolCall.args.CommandLine) || '');
  if (!HEAVY_CMD_RE.test(cmd)) {
    return { decision: 'allow' };
  }

  if (usage.total >= limits.dietWarnTokens && !state.askedDebug150) {
    state.askedDebug150 = true;
    saveState(statePath, state);
    const kLabel = formatK(usage.total);
    return {
      decision: 'ask',
      reason: `⚠️ Context ${kLabel} (≥ 150k) — need /compact or /handover (Allow to continue).`,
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

    const effectiveModel = usage.model || String(payload.modelName || '');
    const statePath = getStatePath(payload.conversationId);
    const { state, limits } = loadState(statePath, usage, payload.transcriptPath, effectiveModel);

    const result =
      eventName === 'PreToolUse'
        ? handlePreToolUse(payload, usage, state, statePath, limits)
        : eventName === 'PreInvocation'
          ? handlePreInvocation(payload, usage, state, statePath, limits)
          : {};

    process.stdout.write(JSON.stringify(result));
  } catch {
    process.stdout.write('{}');
  }
});
