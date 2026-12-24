# Incremental maintenance

Load this reference only when routine maintenance involves multi-category dependencies, file moves/heading renames, L1 promotion edge cases, or cross-platform relay. Ordinary single-category updates run directly from `SKILL.md`.

## Edge cases: write vs. promote

- A phase ending on its own calls for no new status report or diary file; save a separate report only for an explicit deliverable or durable original evidence (reusing an existing report when suitable).
- **First-time L1 creation exception:** Creating a missing standard L1 owner (`ARCHITECTURE.md`, `RUNBOOK.md`, `DECISIONS.md`) is required once its trigger in the root protocol or [authority-model.md](authority-model.md#creating-missing-l1-owners-promotion-triggers) is met. Register its relative link under `L1 Task Context` in the root convention file, move temporary detail out of `.architect/PROJECT_STATE.md`, link it from `New Session Handoff`, and prune the created item's bullet from `Promotion triggers` (removing that section once all three exist).

## Multi-category escalation

- When a change spans categories, check only affected owners via match lines + brief context (headings first for long L1 files):
  - Status, work, issue, or milestone transition → `.architect/PROJECT_STATE.md` (`Current Work`, `Known Issues`, `Next`, `Current Status`; touch `New Session Handoff` only if links changed) + `.architect/ROADMAP.md` if a milestone status changed.
  - Commands, environment, or debugging → `.architect/RUNBOOK.md` (+ `README.md` only if commands appear there).
  - Components, entry points, or data flow → `.architect/ARCHITECTURE.md` + `.architect/PROJECT_STATE.md` (+ `README.md` only if architecture/entry summary appears there).
  - Product spec, roadmap, rules, or lasting trade-offs → existing guidance/rule owner or `.architect/DECISIONS.md` + affected summaries.
- Expand to another L1 file only when a concrete link, dependency, or contradiction points there; stop once affected claims are reconciled. If impact cannot be bounded, report the limit and propose a broader audit.
- Without Git, compare a before/after snapshot at batch close; do not rewrite unrelated facts or history merely because the same term appears there.

## File moves and heading renames

Run a fixed-string search across project docs — including hidden `.architect/history/` — for the old filename or anchor. Inspect **matching lines only** (never load full archived files), check paths relative to referring files, repair links or preserve a compatible target, and verify both incoming and outgoing links still point to the intended content. For bulk relocation, see [the move checks](refactor.md#check-relocations).

## Cross-platform relay

- **Take over naturally.** When asked to continue, the receiving agent takes integration responsibility for the current task using existing project state and work summaries; keep verified results, unfinished work, and `Next` current on handoff. Do not assume access to another platform's chat or require a separate handoff artifact.
- **Check relevant changes.** Compare task-relevant claims with current files; expand only for contradictions, missing evidence, or other writers' changes. Reuse applicable verification when inputs and environment have not changed; do not repeat all prior tests or the full handoff review merely because the platform changed. Git is optional.
- **Coordinate only actual parallel work.** Briefly agree distinct file scopes and one integrator. Executors may update scoped technical docs; the integrator reconciles overall state. If scopes overlap, agree one writer or sequence edits. Sequential work needs no registration, lock, role file, or extra approval (these are cooperation rules, not enforced concurrency protection).
