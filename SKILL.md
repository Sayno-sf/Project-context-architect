---
name: project-context-architect
description: Maintain file-based project context for cross-session continuity and cross-agent handoffs. Use when setting up or consolidating AGENTS.md and .architect/ docs, fixing stale documentation or conflicting TODOs, auditing handoff readiness, or updating project state, architecture, decisions, and runbook after verified changes. Skip for ordinary coding sessions in repos whose root AGENTS.md already orients the session; manages project context, not business implementation.
---

# Project Context Architect

Keep a small, current authority set: one fact per owner, links from summaries, history separated in `.architect/history/`. An explicit current user decision can supersede stale authority (record it in the owner during authorized maintenance); old chat history is not current authority.

Default to `.architect/` for project state, architecture, operations, decisions, and context history; keep the root agent convention file (`AGENTS.md` or existing platform equivalent) at project root linking into `.architect/`. Create only documents with substantive content and keep `.architect/` versioned.

## Choose the scope

**Routine maintenance is the default for a bounded update.** Never turn a small update into a repository audit or full handoff test. Execute ordinary single-category updates directly without loading extra references:

1. **Locate:** Read only the affected owner section (check headings first in long L1 files like `DECISIONS.md` or `RUNBOOK.md`). Never reread an already-read file in the same single-writer session unless externally modified or dropped by context compaction.
2. **Verify:** Match evidence to category; distinguish source, build, loaded service, and user acceptance, and keep facts, plans, and unknowns separate.
3. **Route impact:** Check only directly dependent summaries (status/task → `PROJECT_STATE.md` + `ROADMAP.md` if milestone status changed; commands/env → `RUNBOOK.md` + `README.md` if listed; architecture/entry → `ARCHITECTURE.md` + `PROJECT_STATE.md`; spec/roadmap/rules/decisions → `SPEC.md` / `ROADMAP.md` / rule owner / `DECISIONS.md` + affected summaries) via match lines + brief context; do not open unaffected L1 files.
4. **Reconcile:** Replace stale claims in place, retire outdated issues/`Next` items, and report ordinary progress in chat (no status diaries).
5. **Batch close:** Inspect the diff, changed claims, and affected links once per coherent batch (no authority impact = no authority edit).

- **L1 promotion trigger:** During routine maintenance, if a project gains its first runnable commands, multi-module source architecture, or durable technical or product decision while the corresponding `.architect/` L1 file does not exist yet, read [promotion triggers](references/authority-model.md#creating-missing-l1-owners-promotion-triggers), create that owner, and register it in the root convention file and `.architect/PROJECT_STATE.md`.
- **When to load [maintenance.md](references/maintenance.md):** Only for cross-platform relay, file moves/heading renames, or unclear multi-category impact.

For broader requests, select one mode and read only its reference:
- **BOOTSTRAP** — establish a missing handoff system: [bootstrap.md](references/bootstrap.md).
- **REFACTOR** — consolidate scattered or conflicting context, including archive moves and approval-gated cleanup: [refactor.md](references/refactor.md).
- **CHECK** — inspect requested context or handoff readiness (read-only unless repairs are requested): [check.md](references/check.md).

For interactive product discovery or authoring `.architect/SPEC.md` / `.architect/ROADMAP.md` before or alongside context setup, use the companion **`product-grill`** skill (`skills/product-grill/` when bundled in this plugin).

Honor explicit scope: a finding may justify wider inspection, never unauthorized edits. Read [authority-model.md](references/authority-model.md) only for ownership assignment, L1 promotion, or conflict verification; read [protocol-templates.md](references/protocol-templates.md) only for `BOOTSTRAP`, `REFACTOR`, or archiving history; consult a single [example](examples/bootstrap/) only if a file's shape is unclear.

## Working rules

- **Read discipline:** Read L0 (`AGENTS.md` + `.architect/PROJECT_STATE.md`) once per session. Skip `.architect/history/`, superseded docs, and scratch notes routinely; read a cited historical/report passage only for a live requirement, sign-off, or needed evidence. For a past issue, follow the link from `DECISIONS.md` or its owner (search the likely archive by symptom only if missing). Consult source/runtime evidence when required.
- **Truthfulness & preservation:** Implementation never establishes intended product rules; never compromise incompatible claims; ask only when a material semantic/permission choice remains unresolved. Before feature, scope, UX/contract, or direction changes (not routine internal bugfixes or read-only questions), check relevant headings/sections of existing product guidance (`SPEC.md`, `ROADMAP.md`, `PRODUCT_RULES.md`, `LEARNING_RULES.md`, or reused equivalent) and project constraints; if a proposed change materially contradicts them — and the user has not already explicitly directed revising the guidance — pause to confirm whether to adjust the plan or revise the guidance doc first. Preserve business behavior, project instructions, runtime consumers, unrelated edits, and valuable history.
- **Deliverables, links & renames:** Save a separate report only for an explicit deliverable or lasting original evidence. Cite shared records by relative path and external originals by stable URL or record ID. For moves/renames, fixed-string search project docs including `.architect/history/` (matching lines only). Preserve inbound and outbound targets. Respect any separate removal approval.
- **Cross-platform relay:** The requested successor integrates the current task from existing state and checks only task-relevant changes; agree file scopes + one integrator only for concurrent edits (never add locks, boards, or extra approvals for routine work). See [relay guidance](references/maintenance.md#cross-platform-relay) when coordinating handoff/parallel work.

## Verification and reporting

- **Mechanical check (optional / when required):** Run `python -B scripts/check_project_context.py /path/to/project` once per batch (`0` pass, `1` errors or strict warnings, `2` invocation/config failure). Routine checks stay scoped to owners. For large moves or possible drift see [optional review scopes](references/project-checks.md#optional-review-scopes) (`--audit-links PATH`, `--since-state`). For tracked moves, see [move verification](references/project-checks.md#verify-a-tracked-move-batch). Report unchecked scope. Mechanical PASS never proves factual truth or deployment.
- **Handoff readiness:** Run the full [fresh-session test](references/fresh-session-test.md) only after `BOOTSTRAP`, broad `REFACTOR`, or requested handoff/milestone readiness; routine maintenance rechecks only affected answers. Unresolved in-scope stale authority blocks completion — report concrete blockers without guessing.
- **Reporting:** State outcome, affected owners, verification scope, and material uncertainty (short paragraph for small updates; omit empty fields, unchanged read orders, and mandatory no-op reports). For broad audits, name the mode and use `GOOD` (all 7 answers pass + no material conflict in scope), `NEEDS_ATTENTION` (defects found), or `NOT_ASSESSED` (full readiness not tested).
