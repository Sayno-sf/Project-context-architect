---
name: product-grill
description: Interactively interview developers (grill-me + plan-mode style) to clarify product intent, resolve design trade-offs one decision at a time, and author .architect/SPEC.md and optional .architect/ROADMAP.md aligned with project-context-architect. Use when a project lacks a product spec/guidance doc, requirements are vague, or a major product direction change needs structured alignment before coding. Skip for clear, bounded coding tasks or routine bugfixes that do not need product-level alignment; authors guidance docs, not business code.
---

# Product Grill

Clarify **product intent** — what is being built, for whom, core user flows, hard boundaries/`Non-goals`, acceptance criteria, and macro milestones — before code hardens the wrong assumptions. Manages product guidance documents (`.architect/SPEC.md` and optional `.architect/ROADMAP.md`), not business-code implementation.

## Core discipline

- **Facts from the repo, decisions from the user:** Before asking Question 1, silently inspect existing project context (root agent convention file, `.architect/PROJECT_STATE.md`, `README.md`, and any existing spec/PRD/entry points). Never ask for facts already present in the repo; only put genuine **product, scope, or trade-off decisions** to the user.
- **One decision at a time, with a recommendation:** Walk the decision tree upstream-to-downstream, resolving parent choices before downstream details. Ask **one question per turn**, provide 2–3 concrete options plus your **recommended default** and short rationale, and wait for the user's answer before continuing.
- **Scale proportionally (anti-over-spec):** Match depth to project size (small tool: 3–5 decisions → one compact `.architect/SPEC.md`; multi-phase product: full decision tree → `.architect/SPEC.md` + `.architect/ROADMAP.md`). Split `.architect/specs/<module>.md` only when a subsystem genuinely has complex independent behavior. Never write volatile internal architecture or pseudocode into `SPEC.md` (that belongs in `.architect/ARCHITECTURE.md`).
- **Confirm before writing:** Never create or overwrite guidance docs until you present a concise **Alignment Summary** and the user confirms it.

## Choose the mode

- **CREATE (default when no spec exists):** Inspect repo context → read [interview-guide.md](references/interview-guide.md) → grill decision tree one question at a time → confirm Alignment Summary → read [spec-templates.md](references/spec-templates.md) → write `.architect/SPEC.md` (and `.architect/ROADMAP.md` only for multi-phase products) and register it.
- **REVISE (direction change or spec conflict):** Check headings first and read only the affected section of the existing spec/roadmap → follow [REVISE mode](references/interview-guide.md#5-revising-an-existing-spec-revise-mode) to grill only impacted branches → confirm proposed diff → update in place, verify inbound links/anchors on heading renames, log any superseded durable trade-off in `.architect/DECISIONS.md`, and reconcile affected summaries.
- **STRESS-TEST (read-only):** Follow [STRESS-TEST mode](references/interview-guide.md#6-stress-testing-an-existing-spec-stress-test-mode) to expose contradictions, hidden assumptions, and missing edge cases in an existing spec/PRD/proposal without editing files unless requested.

## Integration with `project-context-architect`

Follow [spec-templates.md](references/spec-templates.md#integration-with-project-context-architect) when writing files:

- **One fact, one owner:** Reuse an existing equivalent spec path (e.g., `docs/SPEC.md`) instead of duplicating it. Keep `SPEC.md` strictly on intended behavior (never mark planned features `Implemented` in `PROJECT_STATE.md`), keep `PROJECT_STATE.md > ## Non-goals` as a 1-line pointer to `SPEC.md#scope--non-goals` plus temporary exclusions, and keep `ROADMAP.md` strictly on macro milestones.
- **Case A (`.architect/` already bootstrapped) vs. Case B (not bootstrapped yet):** In Case A, register relative Markdown links under `L1 Task Context` in the root convention file, link from `PROJECT_STATE.md > New Session Handoff`, ensure the scoped **Intent conflict guardrail** exists, and log lasting trade-offs in `DECISIONS.md`. In Case B, write the guidance doc(s) without broken links to absent files and offer a brief soft suggestion to run **`project-context-architect` (`BOOTSTRAP`)** next.
- **Read & link discipline:** Read L0 once per session, skip `.architect/history/` unless explicitly referenced, and verify every created/updated relative link and anchor resolves.
