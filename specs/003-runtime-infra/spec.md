# Feature Specification: Runtime topology and provider switch

**Feature ID**: 003-runtime-infra
**Status**: Implemented
**Created**: 2026-12-30
**Owner**: Annapurna team

## Summary

The system must run end to end on a developer's Mac with the lowest cost and
latency, and must let each speech stage be cloud or local without code changes.
This spec governs what runs where, how the pieces reach each other, and how a
caller gets from a browser to a working agent.

## User scenarios (acceptance)

- **S1** — Given a fresh checkout and an OpenAI key, when the operator runs the
  documented start steps, then the browser at the web address can hold a full
  voice conversation.
- **S2** — Given the operator wants no per-minute speech cost, when they set both
  speech providers to local and start the local servers, then the conversation
  works with no audio leaving the machine.
- **S3** — Given the operator flips one stage's provider, when they restart the
  agent, then only that stage changes; no code is edited.
- **S4** — Given the browser requests access, when it connects, then it first
  obtains a scoped, short-lived token and only then joins the media room.
- **S5** — Given the agent runs as a container on a non-Mac host, when configured,
  then it still reaches the speech servers and services (the Docker path remains
  available).

## Functional requirements

- **FR-001** The stateless, GPU-free services (media server, token server,
  reservation API, database, web) MUST run as containers.
- **FR-002** On Apple Silicon, the speech models MUST run natively (not in a
  container), because the container runtime has no GPU access there.
- **FR-003** The agent MUST run natively by default and reach the services over
  published localhost ports; it MUST remain runnable as a container on hosts where
  that is preferred.
- **FR-004** Each speech stage MUST select its provider by configuration; cloud
  and local paths MUST share one code path.
- **FR-005** The browser MUST obtain a scoped, short-lived token before joining
  the media room.
- **FR-006** The LLM MUST stay on the cloud provider regardless of speech-stage
  settings.
- **FR-007** The documented start procedure MUST bring the full system up, and the
  system MUST expose health checks for the speech servers.

## Key entities

- **Runtime zone** — browser, container stack, native host processes, cloud.
- **Provider selection** — per-stage setting (speech-to-text, text-to-speech)
  with values cloud or local; the LLM is fixed to cloud.
- **Access token** — a short-lived, room-scoped credential minted for the browser.

## Constitution alignment

- Article II (provider-agnostic): FR-004 is the article; one plugin, base_url swap.
- Article V (local-first): FR-002 + the local setting enable on-device audio.
- Runtime Constraints: the Docker-vs-native split and dev-credential caveats.

## Out of scope

- Kubernetes / multi-node deployment, autoscaling, and managed TURN (see the HLD
  hardening section for pointers).

## Open questions

- None. (Resolved: the agent default is native; the container path is kept behind
  an opt-in profile.)

## Acceptance criteria (definition of done)

- [x] Documented start steps bring up a working call.
- [x] Local mode keeps audio on-device; provider flips need no code edits.
- [x] Browser flow obtains a token before joining; health checks exist.
