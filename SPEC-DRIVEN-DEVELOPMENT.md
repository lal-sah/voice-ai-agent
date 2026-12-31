# Spec-driven development kit

This repo ships a GitHub Spec Kit-style workflow: you describe a change as a
**spec**, turn it into a **plan**, break the plan into **tasks**, then
**implement** — with a **constitution** as the non-negotiable authority the whole
way. Nothing gets built without a spec it can be checked against.

## The lifecycle

```
/constitution  -> set or amend the project's non-negotiable principles
/specify       -> turn a feature description into specs/<id>/spec.md (WHAT/WHY)
/clarify       -> resolve every [NEEDS CLARIFICATION] by asking you
/plan          -> specs/<id>/plan.md (HOW), gated by a Constitution Check
/tasks         -> specs/<id>/tasks.md, ordered and tests-first
/analyze       -> read-only audit for drift and coverage before building
/implement     -> execute tasks in order, tests-first
```

Each stage reads the previous stage's artifact plus the constitution. A later
stage refuses to start if the earlier artifact is missing or unclarified (the
scripts enforce this).

## Layout

```
.specify/
  memory/constitution.md       the authority; principles + governance
  templates/                   spec / plan / tasks / agent-context templates
  scripts/bash/                create-new-feature, setup-plan, check-prerequisites, common
  commands/                    the prompts an AI agent runs for each stage
specs/
  001-reservation-api/         worked example: spec + plan + tasks + contracts/openapi.yaml
  002-agent-conversation/      worked example: spec
  003-runtime-infra/           worked example: spec
SPEC-DRIVEN-DEVELOPMENT.md      this file
```

The three `specs/` folders are filled in to match the app as it stands, so they
double as documentation and as examples of what a good spec/plan/tasks set looks
like here.

## Using the commands

The prompts in `.specify/commands/` are agent-agnostic. To use them as Claude
Code slash commands, copy them where Claude Code looks for commands:

```bash
mkdir -p .claude/commands
cp .specify/commands/*.md .claude/commands/
```

(They live under `.specify/commands/` in this kit because `.claude/` is a
protected path in some environments; copying them in is a one-time step you run
locally.) Then `/specify`, `/plan`, and so on are available in-session. With
another agent, point it at the same prompt files.

## Starting a feature by hand

You don't need an agent to use the kit:

```bash
# 1) create the spec folder + branch, seeded from the template
.specify/scripts/bash/create-new-feature.sh "let callers cancel a booking"

# 2) edit specs/<id>/spec.md until no [NEEDS CLARIFICATION] remain

# 3) seed plan.md + tasks.md (refuses while clarifications remain)
.specify/scripts/bash/setup-plan.sh

# 4) gate checks before each stage
.specify/scripts/bash/check-prerequisites.sh --for tasks
.specify/scripts/bash/check-prerequisites.sh --for implement
```

Make the scripts executable once: `chmod +x .specify/scripts/bash/*.sh`.

## The rules that matter most

From the constitution, these shape every spec:

1. **Spec-first** — no code without an approved spec.
2. **Provider-agnostic** — cloud vs local is config, never a second code path.
3. **Tool-boundary integrity** — the agent states only tool facts; books only on
   explicit confirmation.
4. **Deterministic, testable core** — reservation logic is covered by tests that
   need no keys or mic.
5. **Local-first privacy** — a mode where audio never leaves the machine.
6. **Observability & idempotency** — tool calls logged; no overbooking.

A plan that strains one of these must either drop the strain or record it, with
justification, in its Complexity Tracking table. "It was easier" is not a
justification.
