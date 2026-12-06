---
trigger: model_decision
description: "Live runtime observation, Frida/GDB/Rizin instrumentation, browser/Electron capture & AgentEnv cleanup."
---

# runtime-and-capture-safety.md — Dynamic Observation, Instrumentation & Cleanup Rules

## 1. EXPLICIT AUTHORIZATION FOR LIVE EXECUTION & MUTATION
1. **Static Before Dynamic**:
   - Always prefer static inspection or offline capture analysis (`.har`, `.saz`, `.pcap`, `.sqlite`, core dumps, UEFI/UnityFS offline readers) when it can answer the user's question.
   - Do NOT launch unknown native binaries, inject Frida scripts, run GDB/Rizin commands, or execute write scenarios against a live web app unless the user's task explicitly requests runtime observation and names the target.
2. **Browser, Electron & AgentEnv Safety**:
   - Passive observation (`list_browser_targets`, `inspect_web_page`, `observe_web_session`, `list_electron_targets`) never clicks, navigates, or mutates state.
   - Active browser scenarios (`capture_browser_scenario`) must set an explicit `timeout_ms` and `expected_status` on every step.
   - When recording a web or desktop `AgentEnv` bundle that performs write operations (`POST`/`PUT`/`PATCH`/`DELETE`), verify that the user confirmed the target instance is disposable or seeded for testing.
   - Never ask for plaintext passwords in chat; always reference credentials via environment variables (`{source: "secret", secret_id: "..."}`).

## 2. MANDATORY LIFECYCLE, PATH & SESSION CLEANUP
1. **Always Close Opened Sessions**:
   - Close native binary sessions with `close_binary` once the investigation is complete (export or checkpoint Evidence via `export_evidence_bundle` / `reset_investigation(save_path)` before closing).
   - Close dynamic instrumentation sessions with their matching tool (`close_frida_session`, GDB/Rizin close) and verify cleanup completion.
   - If an operation reports `cleanup_incomplete`, retry the exact cleanup owner before starting new work that requires those resources.
2. **REA v7.0.0 Absolute-Path & Windows Conventions**:
   - Over MCP, always pass **absolute local paths** to `inspect_pcap_capture`, `start_rizin_debug_session`, `start_gdb_session` (including `inferior_tty`), `load_frida_script`, and `instrument_with_frida`.
   - When running CLI commands on Windows PowerShell, invoke `npx.cmd` with kebab-case options (e.g., `npx.cmd -y rea-agents@7.0.0 ...`), and store temporary Evidence/view JSON files in the conversation's `scratch/` directory or `$env:TEMP`.
