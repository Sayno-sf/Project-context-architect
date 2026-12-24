# REFACTOR

Use this mode for an established project whose context is scattered, duplicated, stale, contradictory, or costly for a fresh session to load.

To rehearse or regression-test this mode, run it against the deliberately broken reference project in [fixtures/messy/](../fixtures/messy/); see its README for expected outcomes.

## Audit inventory

Inspect root Markdown, `.architect/`, project instructions, README files, relevant `docs/`, status and planning files, reviews, prompts, manifests, runtime configuration, entry points, and recent code needed to verify current behavior. Build a working inventory with one classification per relevant document:

- `CURRENT_AUTHORITY` — presently owns current truth;
- `HISTORICAL` — useful record that no longer governs current behavior;
- `SUPERSEDED` — replaced by an identified authority or later decision;
- `DUPLICATE` — restates a fact owned elsewhere without independent historical value;
- `WORKING_NOTE` — provisional material that is neither authority nor durable history.

This inventory is working analysis; include it in the final response only if the user asks.

Audit the project-root agent convention file (by default `AGENTS.md`; see the naming rule in authority-model.md) for both `New Session Protocol` and `Authority Maintenance Protocol`. Classify overlapping maintenance rules as duplicates to consolidate; do not propagate the root protocols into nested copies of the convention file.

## Bound the cleanup

- Separate read access from edit scope. For documentation-only maintenance, inspect permitted source as evidence and leave implementation, user data, generated outputs, deployments and adjacent worktrees untouched. A documents-only reading request also excludes source inspection.
- Identify the current checkout and existing edits. Record baseline paths and content for the files you will move or merge, including untracked originals if in scope. A clean Git baseline works only where it matches the starting files. Without Git, use a scoped inventory in memory or a temporary snapshot. Do not copy secrets into a report.
- Check loaders, tests, generators, packaging manifests, ignore rules and literal path fragments, including paths assembled from segments. Keep path-bound fixtures, evidence, generated reports and runtime prompts in place unless consumer changes are authorized. Link from a single index. Prefer a directory-level historical label when individual reports are already unambiguous or generated. Keep live candidate plans visibly separate from retired tasks.
- Honor deletion constraints independently of permission to relocate or condense. For approval-gated removals, list exact paths, reasons, unique material to preserve and replacement links. Wait for the scoped approval while continuing other work. Preserve the original if approval is absent. Do not treat a merge as permission to remove its inputs, or a file approval as covering directory cleanup. For authorized empty-directory removal, check hidden entries, exact resolved scope and redirects, then remove empty leaves non-recursively.

## Detect material conflicts

Compare every current-looking claim about:

- current sprint or task;
- current architecture and state ownership;
- runtime, test, build, ports, and environment;
- product rules and permission boundaries;
- main entry point;
- next step and stop condition.

For each conflict, identify its authority category and use [category-aware conflict verification](authority-model.md#category-aware-conflict-verification). A conflict is resolved only when the owner holds verified truth and competing current-looking claims no longer masquerade as authority. Treat implementation that violates a maintained product invariant as possible drift or a defect, not automatic evidence that the invariant changed.

When local history is available and in scope, compare the last state edit with later commits and relevant working changes. The optional [`--since-state`](project-checks.md#optional-review-scopes) gives a first lead. Check launchers, defaults, fallbacks, settings and failure paths against their owners. Separate dependency setup, first start, reuse of old builds/processes and actual reload. Record source, build, loaded instance and user acceptance with their own scope and evidence. A recent documentation commit or an open port proves none of the other stages.

## Consolidate authority

Read [authority-model.md](authority-model.md) for ownership and [protocol-templates.md](protocol-templates.md) for root protocol merging and archive headers. Reuse sound existing owners. Create only missing authority categories. Consolidate current truth into the owner, replace full duplicate descriptions with links, and keep `.architect/PROJECT_STATE.md` present-focused. Replace old current statements instead of stacking dated updates; reconcile Known Issues, Next and handoff pointers. Scope source/build/deployment/acceptance claims to their actual evidence.

An explicit current user decision may resolve stale repository authority; codify the accepted decision in its owner before completion. When an unresolved semantic choice affects behavior or permissions, pause that choice for user review while continuing independent cleanup. Record it under `Still Uncertain`; do not convert uncertainty into an ADR or current-state assertion.

Merge the two root protocols from [protocol-templates.md](protocol-templates.md) into the project-root agent convention file with semantically equivalent existing rules (omit `Promotion triggers` for standard L1 files that already exist after consolidation). Preserve project-specific constraints, remove duplicate protocol text, and retain the event-driven authority delta completion gate.

## Archive history

Move historical documents from the root into a discoverable `.architect/history/` taxonomy appropriate to the repository, using the headers in [protocol-templates.md](protocol-templates.md#historical-artifacts). Add historical or superseded labels and relative replacement links. Preserve useful provenance. Record old-to-new paths in the working inventory; verify every moved artifact retains its substantive content and inbound links, including anchors. Compare business paths and bytes with the pre-edit baseline, including additions and removals. Function names alone are insufficient. For a pure duplicate with no historical value, prefer reducing it to a redirect note or report it for user-directed removal rather than destroying it silently.

Update links affected by moves when they remain useful. Consolidate context owners under `.architect/`; keep README, agent entry files and project-required configuration or contribution documents at the root. Check existing `.architect/` content before moving into it; reconcile rather than overwrite a conflicting destination.

## Check relocations

For bulk moves, keep an old → new map during the task. Reject path collisions before writing. Relink from the **new referring file** to the mapped target, including outbound links from moved documents, inbound links from unchanged documents and archives, directory links, images, and fragments. Compare resolved target identities before and after. A link can resolve successfully to a same-named file in the wrong directory. Preserve outside-root references lexically without following them.

Compare every mapped artifact to its original. For tracked one-to-one moves with a matching Git baseline, [check_moves.py](project-checks.md#verify-a-tracked-move-batch) can compare an in-memory map without saving a report. Verify asset bytes, and account for Markdown changes individually (e.g. historical headers, link rebasing or approved condensation). For merged indexes, check the union of unique entries and anchors before removing any approved input. Report moves separately from deletions even when Git's similarity heuristic shows add/delete pairs. Prefer focused navigation over sweeping edits to evidence.

Use [`--audit-links`](project-checks.md#optional-review-scopes) on the exact affected documentation trees and referring files when useful. Check the returned coverage and exclusions. It verifies destinations, not semantic identity, completeness of a merge or preservation of original bytes. Verify those separately.

## Verify recovery

Run `python -B scripts/check_project_context.py /path/to/project` where available alongside the evidence-based handoff review (see [project-checks.md](project-checks.md) for optional scopes, configuration and result interpretation). The fixture-specific `verify_refactor.py` is not a checker for arbitrary repositories.

Run the fresh-session test from [fresh-session-test.md](fresh-session-test.md) using the post-refactor files. Then verify:

- every audited current-looking document is classified;
- every material conflict is resolved or explicitly uncertain;
- each current fact has one owner;
- archived artifacts are clearly historical and reachable, with stable locations for consumer-bound records;
- root history no longer competes with current authority;
- runtime claims match repository evidence;
- the root agent convention file contains one coherent authority-maintenance protocol, permits no-op tasks to avoid document churn, and blocks completion when affected authority is stale;
- no business source file changed and every removal matches the authorized scope.

For large cleanups, report the meaningful before/after L0 cost, moved vs. removed paths, what stayed in place and why, inspected vs. unchecked links, and the seven-question result. Treat L0 length as a diagnostic. Explain growth needed to restore missing instructions or evidence. Never remove constraints just to shrink the count. Keep operational readiness separate from document readiness.

REFACTOR is complete only when a fresh session can orient from the minimum authority and no unmarked historical artifact plausibly reads as current truth.
