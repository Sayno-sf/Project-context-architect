# Protocol Templates and Document Shapes

Load this file only during `BOOTSTRAP`, `REFACTOR`, or when creating `.architect/PROJECT_STATE.md` or archiving history. Routine maintenance does not need it; for L1 promotion triggers and minimal L1 shapes, see [authority-model.md](authority-model.md#creating-missing-l1-owners-promotion-triggers).

## Root agent convention protocols

Preserve existing project rules. Merge both protocols once into the root agent convention file (`AGENTS.md` or existing platform equivalent), merging semantically equivalent rules instead of duplicating them; keep root protocols out of nested copies. Generated protocols must work without this skill installed (never link to skill-relative paths).

> **Conditional L1 promotion block:** Include `### Promotion triggers` **only** for standard L1 files (`RUNBOOK.md`, `ARCHITECTURE.md`, `DECISIONS.md`) that do not exist yet; remove each item once created, and remove the entire subsection once all three exist.

```md
## New Session Protocol

- **L0 (read once/session):** [AGENTS.md](AGENTS.md), [PROJECT_STATE.md](.architect/PROJECT_STATE.md).
- **L1 Task Context (read only if needed; check headings first in long files, read target section only):**
  - product spec → [SPEC.md](.architect/SPEC.md)
  - roadmap → [ROADMAP.md](.architect/ROADMAP.md)
  - architecture → [ARCHITECTURE.md](.architect/ARCHITECTURE.md)
  - rationale → [DECISIONS.md](.architect/DECISIONS.md)
  - operation → [RUNBOOK.md](.architect/RUNBOOK.md)
  - domain terms → [DOMAIN.md](.architect/DOMAIN.md) or [CONTEXT.md](.architect/CONTEXT.md)
  - product rules → [PRODUCT_RULES.md](.architect/PRODUCT_RULES.md)
  *(List only existing L1 files; use the repo's actual paths if different.)*
- **Reuse & skip:** Never reread an already-read file in the same single-writer session unless externally edited or dropped by context compaction. Skip `.architect/history/`, superseded docs, and scratch notes routinely; read a cited historical/report passage only for a live requirement, sign-off, or needed evidence. For past issues, follow decision/owner links (search archive by symptom only if missing). Consult source/runtime evidence when needed.
```

```md
## Authority Maintenance Protocol

Report ordinary progress in chat; no authority impact = no edit. Write a separate report only for an explicit deliverable or lasting original evidence. Read-only review reports proposals without editing.

### Incremental maintenance
1. **Locate:** Read only the affected owner section (headings first in long L1; follow New Session reuse rule). Update `Current Work` only if main work or `Next` changed.
2. **Verify & route impact:** Distinguish source, build, loaded service, and user acceptance; separate facts, plans, and unknowns. Implementation alone never changes product rules. Check only directly dependent summaries (status/task → `PROJECT_STATE.md` + `ROADMAP.md` if milestone status changed; commands/env → `RUNBOOK.md` + `README.md` if listed; architecture/entry → `ARCHITECTURE.md` + `PROJECT_STATE.md`; spec/roadmap/rules/decisions → existing guidance/rule owner / `DECISIONS.md` + affected summaries) via match lines + brief context; never open unaffected L1 files unless a real link or contradiction points there.
3. **Intent conflict guardrail:** Before feature, scope, UX/contract, or direction changes (not routine internal bugfixes or read-only questions), check relevant headings/sections of existing product guidance (`L1 Task Context`) and project constraints (`Project rules` / `Non-goals`). If a proposed change materially contradicts them — and the user has not already explicitly directed revising the guidance — pause and cite the clause to confirm whether to adjust the plan or revise the guidance doc first (record lasting trade-offs in `DECISIONS.md`).
4. **Reconcile:** Replace stale claims in place in the same task, retire closed issues/`Next` items, codify accepted user decisions, and preserve runtime consumers and history. Cite shared records by relative path and external originals by stable URL or record ID (no delivery diaries).
5. **Moves/renames:** Fixed-string search across project docs including `.architect/history/` for the old path/anchor (match lines only, never full archives); repair inbound and outbound links, verifying their original targets. Respect the agreed deletion scope.
6. **Batch close:** Check diff, changed claims, and affected links once per coherent batch (not per write). Run documented project checks when required; mechanical PASS ≠ factual truth; report unrelated failures separately.

### Promotion triggers *(include only missing L1s; remove each created item, and drop section once all three exist)*
Create and register the owner in the same task instead of bloating `PROJECT_STATE.md`:
- `.architect/RUNBOOK.md`: first runnable setup, install, start, test, or build command (state cwd + verified/unverified).
- `.architect/ARCHITECTURE.md`: real source with entry point and 2+ modules/layers/boundaries (implemented composition only).
- `.architect/DECISIONS.md`: explicit durable technical/product choice future sessions must not reverse (`## ADR-NNN — Title`, Status/Date/Context/Decision/Reason/Consequence).
On creation: add relative link under `L1 Task Context`, move detail out of `PROJECT_STATE.md` (leave short summary + link), link from `New Session Handoff`, and remove that item's bullet (or this whole section once all three exist).

### Cross-platform relay
- Requested successor integrates the current task from project state/summaries (no cross-platform chat assumed, no extra handoff file).
- Verify task-relevant claims against current files and reuse valid checks when inputs/env match (Git optional).
- Agree file scopes + one integrator only for concurrent edits (executors update scoped technical docs; integrator reconciles state); sequential work needs no locks, boards, role files, or extra approval.

### Full handoff check
Only after establishing/broadly reorganizing context or on explicit readiness requests (routine edits recheck only affected answers and never claim full readiness). Answer all 7 from L0 + named L1 links with file/section evidence: (1) project & audience; (2) current status & work; (3) entry point & start command; (4) components, data flow & state ownership; (5) hard constraints & non-goals; (6) next action & stop condition; (7) existing architecture & ops owners/links. Unimplemented categories may be explicitly absent; missing/contradictory answers fail; unresolved in-scope stale authority blocks completion. Label document review as self-check unless an independent session ran acceptance.
```

## Minimum document shapes

### `.architect/PROJECT_STATE.md`

```md
# Project State

Last Updated: YYYY-MM-DD

## Project
## Current Status
## Current Work
## Implemented
## Known Issues
## Non-goals
## Next
## New Session Handoff
```

Keep `New Session Handoff` a compact link capsule (no restated volatile prose); verify anchors after section renames. Keep only decision-affecting constraints and keep sprint narrative out of current authority. When `.architect/SPEC.md` exists, keep `## Non-goals` as a 1-line link to `SPEC.md#scope--non-goals` plus any temporary phase exclusions.

### `.architect/ARCHITECTURE.md`

Describe only currently implemented composition: entry points, components, boundaries, dependency direction, state ownership, main flows, and a compact module map (split codebase map only at scale).

### `.architect/DECISIONS.md`

Use searchable problem/component titles, explain choice before citing evidence (relative links for shared records; stable URL or system/project/record ID for external originals — never temp paths), and point to relevant passages/headings:

```md
## ADR-NNN — Title

Status: Accepted | Superseded
Date: YYYY-MM-DD

### Context
### Decision
### Reason
### Consequence
```

### `.architect/RUNBOOK.md`

State command working directory (normally project root, not `.architect/`). Verify against scripts/task runners/CI/local run; label unexecuted commands as unverified.

## Historical artifacts

Move non-authoritative sprint/phase/bugfix reviews, old prompts, migration plans, and replaced proposals under `.architect/history/` (`sprints/`, `reviews/`, `bugfixes/`, `superseded/`). Prepend:

```md
> Historical artifact.
> Not authoritative for current project behavior.
```

When replaced, also add:

```md
Status: SUPERSEDED
Superseded by: [current owner or replacement](relative/path.md)
```

Preserve historical artifacts and their substantive content rather than deleting them.
