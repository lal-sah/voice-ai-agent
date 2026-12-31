# Tasks: Switchable, self-hosted dialog brain

**Feature ID**: 004-local-llm-brain
**Plan**: ./plan.md

## Phase 1 — Setup

- [x] T001 Add LLM_PROVIDER + LOCAL_LLM_BASE_URL + LOCAL_LLM_MODEL env reads — agent/agent.py

## Phase 2 — Tests first

- [x] T010 Config-resolution check: _build_llm() points local vs cloud by env — (inspection; no-keys)
- [x] T011 Fail-loud intent for unreachable local brain (S4) — (inspection of error path)

## Phase 3 — Core (make Phase 2 hold)

- [x] T020 Implement _build_llm() with base_url override for local (FR-001,002,003) — agent/agent.py
- [x] T021 Use _build_llm() in AgentSession; log the brain choice (FR-004, VI) — agent/agent.py

## Phase 4 — Integration

- [x] T030 Agent-container env for the docker-agent profile — docker-compose.yml
- [x] T031 LLM_PROVIDER + LOCAL_LLM_* in env sample — .env.example
- [x] T032 Native launcher: localhost brain default + Ollama preflight note — run-agent-mac.sh

## Phase 5 — Polish

- [x] T040 README: local-brain setup (ollama pull/serve), the OpenAI-charge note — README.md
- [x] T041 Amend constitution to 1.1.0 (LLM now swappable) — .specify/memory/constitution.md

## Dependencies

T001 blocks T020; T020 blocks T021/T030/T031/T032. Phase 5 after Phase 4.

## Definition of done

- [x] Brain switches by config, one code path.
- [x] Tool-calling + tool-boundary behavior unchanged on both brains.
- [x] Unreachable local brain fails loudly.
- [x] Constitution Check green; amendment recorded at 1.1.0.
