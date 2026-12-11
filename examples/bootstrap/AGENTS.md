> Fictional example (`remindr`); illustrative claims, not measured test results.

# Agent Instructions

## Project rules

- Python 3.11+; dependencies limited to stdlib, Flask and PyYAML.
- Reminder sources stay under `reminders/` as YAML.
- Tests run offline. Development must not send real Slack/email messages.

## New Session Protocol

- **L0 (read once/session):** [AGENTS.md](AGENTS.md), [PROJECT_STATE.md](.architect/PROJECT_STATE.md).
- **L1 Task Context (read only if needed; check headings first in long files, read target section only):**
  - architecture → [ARCHITECTURE.md](.architect/ARCHITECTURE.md)
  - rationale → [DECISIONS.md](.architect/DECISIONS.md)
  - operation → [RUNBOOK.md](.architect/RUNBOOK.md)
- **Reuse & skip:** Never reread an already-read file in the same single-writer session unless externally edited or dropped by context compaction. Skip `.architect/history/`, superseded docs, and scratch notes routinely; read a cited historical/report passage only for a live requirement, sign-off, or needed evidence. For past issues, follow decision/owner links (search archive by symptom only if missing). Consult source/runtime evidence when needed.

## Authority Maintenance Protocol

Report ordinary progress in chat; no authority impact = no edit. Write a separate report only for an explicit deliverable or lasting original evidence. Read-only review reports proposals without editing.

### Incremental maintenance
1. **Locate:** Read only the affected owner section (headings first in long L1; follow New Session reuse rule). Update `Current Work` only if main work or `Next` changed.
2. **Verify & route impact:** Distinguish source, build, loaded service, and user acceptance; separate facts, plans, and unknowns. Implementation alone never changes product rules. Check only directly dependent summaries (status/task → `PROJECT_STATE.md`; commands/env → `RUNBOOK.md` + `README.md` if listed; architecture/entry → `ARCHITECTURE.md` + `PROJECT_STATE.md`; rules/decisions → existing rule owner / `DECISIONS.md` + affected summaries) via match lines + brief context; never open unaffected L1 files unless a real link or contradiction points there.
3. **Intent conflict guardrail:** Before feature, scope, UX/contract, or direction changes (not routine internal bugfixes or read-only questions), check relevant headings/sections of existing product guidance (`L1 Task Context`) and project constraints (`Project rules` / `Non-goals`). If a proposed change materially contradicts them — and the user has not already explicitly directed revising the guidance — pause and cite the clause to confirm whether to adjust the plan or revise the guidance doc first (record lasting trade-offs in `DECISIONS.md`).
4. **Reconcile:** Replace stale claims in place in the same task, retire closed issues/`Next` items, codify accepted user decisions, and preserve runtime consumers and history. Cite shared records by relative path and external originals by stable URL or record ID (no delivery diaries).
5. **Moves/renames:** Fixed-string search across project docs including `.architect/history/` for the old path/anchor (match lines only, never full archives); repair links or preserve target and verify resolution.
6. **Batch close:** Check diff, changed claims, and affected links once per coherent batch (not per write). Run documented project checks when required; mechanical PASS ≠ factual truth; report unrelated failures separately.

### Cross-platform relay
- Requested successor integrates the current task from project state/summaries (no cross-platform chat assumed, no extra handoff file).
- Verify task-relevant claims against current files and reuse valid checks when inputs/env match (Git optional).
- Agree file scopes + one integrator only for concurrent edits (executors update scoped technical docs; integrator reconciles state); sequential work needs no locks, boards, role files, or extra approval.

### Full handoff check
Only after establishing/broadly reorganizing context or on explicit readiness requests (routine edits recheck only affected answers and never claim full readiness). Answer all 7 from L0 + named L1 links with file/section evidence: (1) project & audience; (2) current status & work; (3) entry point & start command; (4) components, data flow & state ownership; (5) hard constraints & non-goals; (6) next action & stop condition; (7) existing architecture & ops owners/links. Unimplemented categories may be explicitly absent; missing/contradictory answers fail; unresolved in-scope stale authority blocks completion. Label document review as self-check unless an independent session ran acceptance.
