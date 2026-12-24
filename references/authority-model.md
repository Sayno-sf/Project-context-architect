# Authority Model

Use this reference for fact ownership, L1 promotion triggers, and conflict verification. Read [protocol-templates.md](protocol-templates.md) only during `BOOTSTRAP`, `REFACTOR`, or when creating `.architect/PROJECT_STATE.md` or archiving history.

## Authority set

Store project-context documents in `.architect/` by default; keep `README.md` and the root agent convention file at project root linking into `.architect/`, and keep history under `.architect/history/`. Optional checker config/helpers may live in `.architect/context-check.json` and `.architect/tools/`. Keep `.architect/` versioned in VCS.

During authorized `BOOTSTRAP` or `REFACTOR`, consolidate in-scope context into this layout (one current body, no parallel copies), check runtime consumers before moving files (a redirect note cannot replace content a loader expects), and repair inbound links. Read-only `CHECK` reports layout issues without moving files. Explicit project-specific paths remain configurable.

`BOOTSTRAP` always creates the root agent convention file (`AGENTS.md` by default) and `.architect/PROJECT_STATE.md`. Create `.architect/ARCHITECTURE.md`, `.architect/DECISIONS.md`, and `.architect/RUNBOOK.md` only when their category has substantive content.

| Owner | Question | Owns | Excludes |
|---|---|---|---|
| `AGENTS.md` | How should an agent work here? | Dev protocol, review expectations, user constraints, prohibitions, new-session & maintenance protocols | Current status, architecture narrative, sprint history |
| `.architect/PROJECT_STATE.md` | What is true now? | Overall status, current work, implemented capabilities, known issues, non-goals, next step, handoff capsule | Full history, long design rationale, duplicated commands |
| `.architect/ARCHITECTURE.md` | How is the system composed? | Components, boundaries, dependency direction, state ownership, main data flows, codebase map, entry points | Former architecture, speculative future design, sprint timeline |
| `.architect/DECISIONS.md` | Why do stable choices exist? | Accepted/superseded decisions, reasons, links to supporting records | Routine implementation details, status updates |
| `.architect/RUNBOOK.md` | How is the project operated? | Environment, vars, start/test/build commands, ports, verification, debug entry points, common operational failures | Product status, duplicated design material |

## Agent convention file naming

- Reuse an existing root equivalent (`CLAUDE.md`, `COPILOT.md`, `GEMINI.md`, etc.) instead of creating a parallel `AGENTS.md`; merge both root protocols into it and use its name in read maps and reports. Create `AGENTS.md` only when none exists.
- Keep one canonical protocol owner; thin platform adapters may link/import it via platform syntax without duplicating rules. Verify real tool discovery (renaming alone is not proof). Keep root protocols out of nested copies.

## `README.md` and optional authority

`README.md` is the human-facing entry page (what, for whom, where next); it links to authority without owning volatile status, architecture detail, ADR rationale, or full commands.

Add an optional owner only when stable, substantial, and repeatedly needed (prefer an existing equivalent filename; never create empty files for symmetry):
- `.architect/SPEC.md` — **product/intent guidance** (goal, target users, core flows, scope/`Non-goals`, acceptance criteria, and durable product invariants; excludes internal architecture and volatile task status). When `SPEC.md` exists, `SPEC.md#scope--non-goals` owns product non-goals, and `.architect/PROJECT_STATE.md > ## Non-goals` keeps a 1-line pointer (`See [SPEC.md](SPEC.md#scope--non-goals)`) plus any temporary phase exclusions. Keep one compact primary spec; split `.architect/specs/<module>.md` only when a subsystem genuinely has complex independent behavior, linked from `SPEC.md`. Can complement or subsume `PRODUCT_RULES.md` without duplicating rules.
- `.architect/ROADMAP.md` — **macro milestones & priority order** (`M1`/`M2`/`M3` goals, dependencies, deferred items; low-frequency changes). Excludes current in-progress task details, known bugs, and immediate next step, which remain solely in `.architect/PROJECT_STATE.md` (link to the active milestone in one line instead of copying it).
- `.architect/DOMAIN.md` or `.architect/CONTEXT.md` — domain vocabulary (avoid both unless visibly distinct).
- `.architect/PRODUCT_RULES.md` or an existing `.architect/PRODUCT.md` — durable product invariants and permission boundaries (when no full `SPEC.md` exists or rules need a dedicated owner).
- `.architect/LEARNING_RULES.md` — durable learning/pedagogical invariants.
- `.architect/CURRENT_SPRINT.md` — long, fast-changing execution contract only when `PROJECT_STATE.md > Current Work` is genuinely insufficient.

## Creating missing L1 owners (Promotion triggers)

Stop cramming commands, architecture maps, or lasting trade-offs into `.architect/PROJECT_STATE.md` once a missing category becomes real. Create the L1 owner in the same task as soon as triggered:

- **`.architect/RUNBOOK.md`** — first runnable environment setup, dependency install, start, test, or build command. State working directory (normally project root) and label commands verified or unverified.
- **`.architect/ARCHITECTURE.md`** — real source code with an entry point and 2+ distinct modules, layers, or data-flow boundaries. Cover only currently implemented composition, entry points, state ownership, main flows, and a compact module map.
- **`.architect/DECISIONS.md`** — explicit, durable technical or product choice whose rationale future sessions must not reverse. Use `## ADR-NNN — Title`, `Status: Accepted | Superseded`, `Date: YYYY-MM-DD`, and `### Context` / `Decision` / `Reason` / `Consequence`, citing shared records by relative link and external originals by stable URL or system/project/record ID.

On creating a new L1 owner:
1. Add its relative link under `L1 Task Context` in the root agent convention file.
2. Move temporary detail for that category out of `.architect/PROJECT_STATE.md`, leaving a short summary and relative link.
3. Update `.architect/PROJECT_STATE.md > New Session Handoff` to link the new owner.
4. Once all three standard L1 files exist, remove the conditional `Promotion triggers` subsection from the root convention file to keep L0 lean.

## One fact, one owner

Write each complete fact only in its owner; summaries keep a short sentence and relative link. For volatile claims, scope component/repo, environment, state, and verification evidence/date; distinguish source, built assets, loaded service, observed runtime, and user acceptance (never infer one from another, and never access unrequested adjacent deployments).

Keep L0 cheap to read (monitor chars/tokens, repeated claims, and 7-question effort — not just line count). Split substantial L1 detail by stable responsibility; never push release history into `CURRENT_SPRINT.md`. Check runtime consumers (prompt loaders, CI, runtime readers) before changing paths or runtime-facing content.

## Category-aware conflict verification

1. Identify the claim's authority category and check category-appropriate evidence:
   - **runtime/config** → current scripts, config, task runners, CI definitions, env examples, or successful execution;
   - **implementation state/entry points** → current code, tests, observed runtime behavior;
   - **current work/delivery status** → maintained project state, verified progress, explicit current user decisions;
   - **implemented architecture** → current code/config reconciled with accepted ADRs;
   - **product invariants/permissions/intended behavior** → explicit current user decisions and maintained intent/rule owner (`.architect/SPEC.md`, `.architect/ROADMAP.md`, `.architect/PRODUCT_RULES.md`, or equivalent; implementation shows conformance only);
   - **decision rationale** → accepted ADRs or explicit current user decision, not inference from code shape.
2. When authorized, update the owner with verified truth and replace competing current-looking claims with a link, historical label, or supersession marker; otherwise report the proposed reconciliation.
3. Escalate unresolved conflicts affecting product meaning, permissions, or user-visible behavior.
4. **Intent/spec conflict guardrail:** Before feature, scope, UX/contract, or direction changes (not routine internal bugfixes or read-only questions), check relevant headings/sections of existing product guidance (`.architect/SPEC.md`, `.architect/ROADMAP.md`, `.architect/PRODUCT_RULES.md`, `.architect/LEARNING_RULES.md`, or reused equivalent) and project constraints. If a proposed change materially contradicts them — and the user has not already explicitly directed revising the guidance — pause and cite the conflicting clause to confirm whether to adjust the plan or revise the guidance doc first (logging any lasting trade-off in `.architect/DECISIONS.md`).

A buggy implementation violating a maintained product rule is a defect signal, not permission to rewrite the rule. Never synthesize incompatible claims into a compromise.
