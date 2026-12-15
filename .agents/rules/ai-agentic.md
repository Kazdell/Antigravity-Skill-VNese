---
trigger: model_decision
description: "Design AI features, optimize LLM prompts, RAG, long-term memory, agent workflows, or MCP servers."
---

# AI & MCP ENGINEERING (OWASP AISVS v1.01)

1. **Prompt & Context**: Separate `<instructions>`, `<documents>`, `<history>`, `<query>`; keep static prefix first (KV-cache). Put critical constraints at start + brief reminder at end; mask long tool outputs (head/tail). Enforce JSON Schema + boundary validation (`C2.1.4`, `C7.1`, `C7.4`): reject oversized inputs (never silently truncate); halt on model error/refusal; source RAG links from retrieval metadata only. Eval-first (`>= 80%` across edge/empty cases, change 1 variable at a time).
2. **Agent, Memory & MCP Security**:
   - **Instruction Hierarchy**: System > Developer > User > untrusted data (wrap RAG/MCP/web outputs in delimiters + escape closing tags).
   - **Memory (`C08`, `mem0-brain`)**: Isolate tenant/namespace; mask PII before embedding; NEVER write unverified self/tool output to trusted memory (`C8.2.3`); attach linked files for staleness checks.
   - **Reversibility & AuthZ (`C09`)**: Least-privilege tools; lock agent from modifying guardrails/tool-lists (`C9.2.5`); external human approval w/ full args for irreversible actions + timeout/budget/kill-switch; enforce authZ in code/policy engine (`C9.5.3`).
   - **MCP Gate (`C10`)**: No unapproved MCPs; pin tool digests (`C10.4.8`); scoped `tools/list` (`C10.2.4`); validate `Origin`/`Host` (`C10.3.3`); ban `$ref` resolution to network/loopback/private IP (`C10.4.14`); ban secret/payment elicitation (`C10.4.18`). Audit via `/llm-security-auditor` & `/skill-supply-chain-scanner`.
   - **External/Remote LLM Workers**: Bind worker prompts explicitly to workspace MCP tool names (`ws_read_file`, `ws_write_file`, `bridge_post_task`) and forbid fallback writes to remote `/tmp` or `/mnt`. Verify single-stream stability before raising concurrent chat limits.
