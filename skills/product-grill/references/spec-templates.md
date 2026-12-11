# Spec & Roadmap Templates (Aligned with `project-context-architect`)

Read this reference once alignment is confirmed and you are ready to draft guidance documents and register them into the project's context layout.

## Document scope boundaries (One fact, one owner)

| Document | Owns | Must NOT contain |
|---|---|---|
| `.architect/SPEC.md` *(or reused equivalent)* | Intended product behavior: goal, audience, core flows, scope/`Non-goals`, hard product invariants, acceptance criteria, material edge cases | Internal module architecture (`ARCHITECTURE.md`), CLI/deploy runbooks (`RUNBOOK.md`), current task progress or completion checklists (`PROJECT_STATE.md`), volatile low-level pseudocode |
| `.architect/ROADMAP.md` *(multi-phase only)* | Macro milestones (`M1`/`M2`/`M3`), phase goals, milestone exit criteria, phase dependencies, deferred/parking-lot ideas | Active day-to-day task tracking, current known issues, immediate next step (owned solely by `PROJECT_STATE.md`) |
| `.architect/specs/<module>.md` *(split only at scale)* | Deep behavioral contract for a genuinely complex subsystem, linked from `SPEC.md` | Restatements of top-level goals/invariants already owned by `SPEC.md` |

Create **only** documents with substantive content. For a single-phase tool or small app, write only `.architect/SPEC.md` and omit `.architect/ROADMAP.md` and `.architect/specs/`.

## `.architect/SPEC.md` template

Keep present/intended-behavior tone, compact enough for heading-first L1 lookup:

```md
# Product Specification

Last Updated: YYYY-MM-DD
Status: Active | Draft

## Goal & Audience
One to three sentences stating the problem solved, primary users, and primary success metric.

## Core Flows
### Flow 1 — <Name>
- **Trigger / Input:** ...
- **Expected Behavior:** ...
- **Observable Outcome:** ...

## Scope & Non-goals
- **In Scope:** ...
- **Non-goals (Explicitly Out of Scope):** ...

## Product Invariants & Constraints
Hard rules, permission boundaries, data-safety limits, and external side-effect restrictions that implementation must never violate.

## Acceptance Criteria
- Verifiable pass/fail condition tied to Core Flows or Invariants (use plain bullets, not mutable `- [ ]` task checkboxes — delivery status belongs in `PROJECT_STATE.md`).

## Edge Cases & Error Policy
*(Omit if none beyond core flows.)*
Only material failure modes (empty state, partial failure, conflict, compatibility/migration).

## Open Assumptions
*(Omit this section when all decisions are confirmed.)*
- Explicit default assumed pending user validation.

## Linked Sub-specs
*(Omit this section unless complex subsystems warrant dedicated `.architect/specs/<module>.md` files.)*
```

## `.architect/ROADMAP.md` template *(optional, multi-phase only)*

> **Conditional link rule:** Only render `[PROJECT_STATE.md](PROJECT_STATE.md)` as a Markdown link when `.architect/PROJECT_STATE.md` already exists (Case A); in Case B (unbootstrapped repo), keep plain text `.architect/PROJECT_STATE.md` so no broken link is generated.

```md
# Roadmap

Last Updated: YYYY-MM-DD

> Macro milestones only. Current active task, known issues, and immediate next step live in [PROJECT_STATE.md](PROJECT_STATE.md).

## Milestone Overview

| Milestone | Goal | Spec Coverage | Exit Criteria | Status |
|---|---|---|---|---|
| M1 — <Name> | ... | [Flow 1](SPEC.md#core-flows) | ... | Active / Planned / Done |
| M2 — <Name> | ... | ... | ... | Planned |

## Dependencies & Sequencing
*(Omit if obvious or single-track.)*
Key ordering constraints between milestones.

## Deferred / Parking Lot
*(Omit if none.)*
Ideas intentionally postponed so they do not creep into current milestones.
```

## Integration with `project-context-architect`

Follow these steps immediately after writing the guidance doc(s) (`.architect/SPEC.md` or reused repo equivalent, plus optional `.architect/ROADMAP.md`):

### Case A — Repository already uses `project-context-architect`

(Has a root agent convention file — `AGENTS.md`, `CLAUDE.md`, `COPILOT.md`, or `GEMINI.md` — and `.architect/PROJECT_STATE.md`, or configured localized equivalents.)

1. **Register in root `L1 Task Context`:** Add relative Markdown links under `New Session Protocol > L1 Task Context` (or the repo's localized equivalent) in the canonical root convention file, using actual relative paths:
   - `product spec → [SPEC.md](.architect/SPEC.md)` *(or actual reused path such as `[SPEC.md](docs/SPEC.md)`)*
   - `roadmap → [ROADMAP.md](.architect/ROADMAP.md)` *(only if created)*
2. **Ensure the scoped Intent conflict guardrail exists:** Verify the root convention file's `Authority Maintenance Protocol` states that before feature, scope, UX/contract, or direction changes (not routine internal bugfixes or read-only questions), agents check relevant headings/sections of existing product guidance (`L1 Task Context`) and project constraints; if a proposed change materially contradicts them and the user has not already explicitly directed revising the guidance, pause, cite the clause, confirm whether to adjust the plan or revise the guidance doc first, and log lasting trade-offs in `DECISIONS.md`. Add this concise rule if absent without duplicating existing rules.
3. **Reconcile `.architect/PROJECT_STATE.md` without double ownership:**
   - Add relative link(s) to `SPEC.md` (and `ROADMAP.md` if created) under `## New Session Handoff`.
   - Keep `## Non-goals` nonempty without duplicating `SPEC.md`: replace duplicated product non-goals with a 1-line pointer (`See [SPEC.md](SPEC.md#scope--non-goals)`) plus any temporary phase exclusions.
   - If `ROADMAP.md` was created, link `## Current Status` or `## Current Work` to the active milestone in one line rather than copying milestone tables.
   - **Never mark planned `SPEC.md` features as `## Implemented`** — keep planned intent and verified implementation strictly separate.
4. **Avoid duplicating `PRODUCT_RULES.md`:** If `.architect/PRODUCT_RULES.md` already exists, link to it from `SPEC.md > Product Invariants & Constraints` instead of copying rules. Consolidate into `SPEC.md` only with explicit user approval, and if retired/archived, update inbound links and remove its old entry from `L1 Task Context`.
5. **Log lasting trade-offs:** If grilling settled an explicit, durable product or architecture choice whose rationale future sessions must not reverse, record an ADR in `.architect/DECISIONS.md` (creating and registering `DECISIONS.md` if its promotion trigger is now met), using this minimal standalone shape:
   ```md
   ## ADR-NNN — Title
   Status: Accepted | Superseded
   Date: YYYY-MM-DD
   ### Context
   ### Decision
   ### Reason
   ### Consequence
   ```
6. **Verify:** Check the diff and confirm every new relative link and anchor resolves (run the project's documented `check_project_context.py` command if configured).

### Case B — Repository has NOT bootstrapped `.architect/` yet

1. Write `.architect/SPEC.md` (and `.architect/ROADMAP.md` only if multi-phase, omitting any link to nonexistent `PROJECT_STATE.md`) — keep `.architect/` versioned in VCS.
2. Do not silently invent `AGENTS.md` or `.architect/PROJECT_STATE.md` outside the user's request; instead, finish with a brief **soft handoff prompt**: suggest running **`project-context-architect` (`BOOTSTRAP`)** next to establish the root `AGENTS.md` and `.architect/PROJECT_STATE.md` handoff skeleton wired to the new spec.
