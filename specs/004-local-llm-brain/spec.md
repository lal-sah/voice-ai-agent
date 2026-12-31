# Feature Specification: Switchable, self-hosted dialog brain

**Feature ID**: 004-local-llm-brain
**Status**: Implemented
**Created**: 2026-12-30
**Owner**: Annapurna team

## Summary

The dialog brain (the LLM that drives the conversation and calls the tools) must
be selectable between the cloud provider and a free, self-hosted model, so an
operator can run the agent at zero LLM cost. Today the brain is fixed to OpenAI;
even with a "free tokens" allowance, tool-calling traffic bills in practice. This
feature makes the brain a per-stage choice like speech-to-text and text-to-speech
already are, without changing how the agent behaves.

## User scenarios (acceptance)

- **S1** — Given the operator selects the local brain and a running local model
  server, when a call proceeds, then the conversation and every tool call work
  with no request going to the cloud LLM.
- **S2** — Given the operator selects the cloud brain, when a call proceeds, then
  behavior is unchanged from before this feature.
- **S3** — Given the operator switches the brain provider, when they restart the
  agent, then only the brain changes; no code is edited and no other stage is
  affected.
- **S4** — Given the local brain is selected but its server is unreachable, when
  the agent starts or takes a turn, then it fails loudly with a clear message —
  it does not silently fall back or fabricate replies.
- **S5** — Given either brain, when the agent needs a fact or an action, then it
  still calls the reservation tools and books only on explicit confirmation
  (unchanged tool-boundary behavior).

## Functional requirements

- **FR-001** The dialog brain MUST be selectable by configuration between
  `openai` (cloud) and `local` (self-hosted), defaulting to a value the operator
  sets, with no code change to switch.
- **FR-002** The local brain MUST be reached over the same OpenAI-compatible
  interface as the cloud brain; there MUST be one code path, not a fork.
- **FR-003** The local brain MUST support function/tool calling, because the agent
  depends on tools; a model without tool support is not a valid selection.
- **FR-004** Selecting the brain MUST NOT change speech-stage selection, and vice
  versa; the three stages are independent.
- **FR-005** On an unreachable or misconfigured local brain, the agent MUST
  surface the error, not fabricate dialog or silently use the cloud.
- **FR-006** Tool-boundary behavior (no invented facts; book only on explicit
  confirmation) MUST hold identically for both brains.

## Key entities

- **Brain provider selection** — a setting with values `openai` or `local`.
- **Local brain endpoint** — an OpenAI-compatible base URL and a model name for
  the self-hosted server.

## Constitution alignment

- Article II (provider-agnostic pipeline): this feature extends the existing
  per-stage selection to the LLM; cloud vs local is config, one code path. It
  directly realizes Article II for the brain.
- **Supersedes** the earlier Runtime Constraint "the LLM dialog brain is OpenAI
  GPT-class" and spec 003 FR-006 ("the LLM must stay on the cloud provider").
  Those assumed a cloud-only brain; this feature relaxes that to any
  OpenAI-compatible, tool-capable model. The constitution is amended to 1.1.0 to
  record this (see `/constitution`).
- Article III (tool-boundary integrity): FR-005 and FR-006 keep it intact — a
  cheaper brain must not become a lying brain.

## Out of scope

- Which specific local model is "best"; the model is configurable. A sensible
  default and a higher-quality alternative are named in the plan, not fixed here.
- Fine-tuning or hosting infrastructure beyond pointing at an OpenAI-compatible
  endpoint (the operator runs the model server, e.g. Ollama).

## Open questions

- None. (Resolved: the local brain is reached via an OpenAI-compatible endpoint;
  tool-calling capability is a hard requirement on the chosen model, FR-003.)

## Acceptance criteria (definition of done)

- [x] Brain switches by config with one code path.
- [x] Tool-calling works on the local brain; tool-boundary behavior unchanged.
- [x] An unreachable local brain fails loudly.
- [x] Speech-stage selection is unaffected.
