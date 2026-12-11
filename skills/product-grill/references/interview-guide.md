# Interview Guide (Grill-Me + Plan-Mode Convergence)

Read this reference when running `CREATE`, `REVISE`, or `STRESS-TEST` interviews. Keep the conversation focused, decisive, and low-friction.

## 1. Pre-interview scan (silent, bounded)

Before asking the first question, inspect only what is needed to avoid redundant questions:
- Root agent convention file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `COPILOT.md`) and `.architect/PROJECT_STATE.md` if present (read once per session).
- `README.md` and any existing spec, PRD, issue doc, or top-level directory structure / manifests.
- Skip `.architect/history/` and deep implementation files unless directly needed to verify an existing behavior claim.

Summarize in 2–3 lines what you already established from the repo, then ask Question 1.

## 2. Decision-tree branches (upstream → downstream)

Walk only branches that are still unresolved and relevant to the project's scale. Skip any branch already settled by repository evidence or irrelevant to a small tool:

1. **Problem, audience & primary outcome:** Who uses this, what concrete pain does it solve, and what observable outcome proves V1 succeeds?
2. **Core user flows & I/O contracts:** Walk the 1–3 essential end-to-end journeys (trigger → input → expected output / visible state change).
3. **Scope cut & explicit `Non-goals`:** What looks tempting or adjacent but is **explicitly out of scope** for the current milestone so agents do not gold-plate?
4. **Product invariants, permissions & failure boundaries:** What must **never** happen (e.g., silent data loss, unapproved external side effects, auth/role bypass, breaking file formats, offline/privacy constraints)?
5. **Material edge cases & ambiguity resolution:** How should the system behave on empty state, partial failure, conflicting inputs, or backward-compatibility/migration boundaries?
6. **Phasing & milestones *(multi-phase projects only)*:** What is the smallest shippable `M1` vs. later `M2`/`M3` phases, and what dependency order locks them?

## 3. Questioning discipline

- **Strictly one decision per turn.** Never send a multi-part questionnaire; wait for the user's answer before walking to the next branch. (Two tightly coupled yes/no toggles that belong to a single choice may share one turn.)
- **Always lead with a recommendation.** State briefly *why this branch matters*, offer 2–3 concrete options, and highlight your **recommended default** with a one-line rationale.
- **Convert vague goals into testable criteria.** When the user answers with subjective adjectives ("fast", "clean", "flexible", "safe"), propose a concrete, verifiable boundary or metric and confirm it.
- **Challenge hidden contradictions immediately.** If the user's new answer contradicts an earlier decision or an existing repo constraint, surface the trade-off right away instead of smoothing it over.
- **Respect fatigue with an explicit fast-track.** If the user asks to wrap up early ("just use your recommendations for the rest"), present your proposed defaults for the remaining branches in the Alignment Summary and label unconfirmed items explicitly under `Open Assumptions` in `SPEC.md` rather than presenting guesses as settled decisions.

## 4. Plan-mode convergence gate

Before creating or editing any document, present a compact **Alignment Summary**:
- Goal & audience
- Core flows
- In-scope vs. explicit `Non-goals`
- Hard product invariants & boundaries
- Verifiable acceptance criteria
- Macro milestones *(only if `ROADMAP.md` will be created)*
- `Open Assumptions` *(if any remain)*
- Planned files to write/update (e.g., `.architect/SPEC.md`, optional `.architect/ROADMAP.md`, L1 registration links)

Wait for explicit user confirmation ("confirm / looks good / write it") before touching files.

## 5. Revising an existing spec (`REVISE` mode)

When triggered by a direction change or after `project-context-architect`'s Intent conflict guardrail pauses a contradictory request:
1. Check headings of `.architect/SPEC.md` (and `.architect/ROADMAP.md` or reused spec path if affected) and read **only the affected sections**.
2. Identify downstream branches impacted by the change (e.g., changing a `Non-goal` may affect permissions, acceptance criteria, or milestone order).
3. Grill **only** the impacted decision branches one at a time until coherent.
4. Confirm the targeted revision summary, then update `SPEC.md` / `ROADMAP.md` in place — never append a chronological changelog diary inside `SPEC.md`. If any heading is renamed or removed, run a fixed-string search across project docs (including `.architect/history/`, match lines only) to repair inbound anchors.
5. If a previously accepted product/architecture trade-off is being reversed, record or supersede an ADR in `.architect/DECISIONS.md`. Reconcile directly affected summary links/items in `.architect/PROJECT_STATE.md` if it exists and the revision is confirmed (otherwise flag them explicitly for follow-up).

## 6. Stress-testing an existing spec (`STRESS-TEST` mode)

Strictly **read-only** unless the user explicitly asks to apply edits afterwards:
1. Read the target spec, PRD, or proposal (and L0 once if present) to map its stated goals, flows, invariants, and scope boundaries.
2. Interrogate weak seams: internal contradictions, unstated assumptions, ambiguous acceptance criteria, missing failure/permission policies, and scope creep against `Non-goals`.
3. Present findings grouped by risk (Critical gaps → Ambiguities → Suggested tightening questions) with concrete recommendations; if the user wants to resolve them interactively, switch to `REVISE` mode one decision at a time.
