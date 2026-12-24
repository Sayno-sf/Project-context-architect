# Project Context Architect

**Give each project fact a clear home so developers and AI assistants know which document to trust.**

Project Context Architect organizes working rules, project status, architecture, runbooks and decisions. When a fact changes, update it in one place and link to it from summaries. A new session or another agent can then pick up the work from the repository.

[中文](README.md) | **English**

[![CI](https://github.com/Sayno-sf/Project-context-architect/actions/workflows/ci.yml/badge.svg)](https://github.com/Sayno-sf/Project-context-architect/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## When to use it

- **Documents disagree.** A feature shipped, but an old plan still lists it as pending. Update the state page and keep the plan as historical evidence.
- **The project has outgrown its folders.** Consolidate old notes and duplicate indexes while protecting files used by tests, packaging or runtime loaders.
- **Someone needs to take over.** Start with the working rules and current state. Follow task-specific links and update only the facts that changed.

## What's new in [v0.6.0](https://github.com/Sayno-sf/Project-context-architect/releases/tag/v0.6.0)

| Question | How to check |
|---|---|
| Did a launcher or setting change after the state page was updated? | `--since-state` reports the count and a sample of non-Markdown paths with net changes in local Git history. |
| Do old links survive a documentation split? | `--audit-links` checks links and anchors in selected files and directories. Archives stay out of current-state comparisons. Outside-root references are reported separately. |
| Does a working link now point at the wrong file with the same name? | [Move verification](references/project-checks.md#verify-a-tracked-move-batch) compares mapped paths, Markdown content, link destinations and asset bytes against a Git baseline. |

The default check now recognizes `.architect/PRODUCT.md`. [Try the checks](#further-use) · [Full changelog](CHANGELOG.md)

## Install

Choose your platform. Install the **complete repository directory**, preserving its contents. For a direct skill installation, name the directory `project-context-architect`.

### Universal Skills CLI

With Node.js/npm installed, use the Skills CLI. Choose a supported agent and installation scope when prompted; actual skill loading depends on that agent.

```bash
npx skills add Sayno-sf/Project-context-architect --skill project-context-architect
# Optional companion skill (product-grill) for interactive SPEC & roadmap authoring:
npx skills add Sayno-sf/Project-context-architect --full-depth --skill product-grill
```

List the skills discoverable in the repository without installing (add `--full-depth` to include the bundled companion `product-grill`):

```bash
npx skills add Sayno-sf/Project-context-architect --full-depth --list
```

Verify the source is **`Sayno-sf/Project-context-architect`**, not a similarly named skill from another repository. Directory search visibility and direct GitHub installation are separate checks; see the maintainer [discovery checks](PLUGIN.md#discovery-checks).

### Codex

In Codex with local skill support, send:

```text
Use skill-installer to install project-context-architect from the root of:
https://github.com/Sayno-sf/Project-context-architect
Keep the complete directory. If already installed, back up the old copy before
updating it, and tell me the actual installation path.
```

To also use the companion `product-grill` skill, install/copy the self-contained `skills/product-grill/` directory into your local skills directory as `product-grill`.

### Claude Code

Run in your terminal (the plugin bundles the root `project-context-architect` skill and `skills/product-grill/`):

```bash
claude plugin marketplace add Sayno-sf/Project-context-architect
claude plugin install project-context-architect@project-context-architect-marketplace
```

### Other assistants with local skill support

Download and extract a source archive from [Releases](https://github.com/Sayno-sf/Project-context-architect/releases). Name the complete directory `project-context-architect` in your assistant's supported skills directory; if you also want `product-grill`, copy the self-contained `skills/product-grill/` folder beside it as `product-grill`. Loading behavior depends on the platform.

Confirm that your assistant can discover the skill, then open the target project. See [PLUGIN.md](PLUGIN.md) for installation and validation details.

## First use

Copy one of these prompts into a session for your project. Describe the task in ordinary language; you do not need to memorize mode names.

### 1. Check without changing files

```text
Use project-context-architect to review this project's handoff documents, read-only.
Identify stale status, duplicated facts and missing entry points. Give file
locations and the smallest suggested repairs.
```

You get a report stating what was inspected. The check itself does not edit files or archive material.

### 2. Establish or organize project documents

```text
Use project-context-architect to organize the project docs. You may read source
to verify claims. Edit documentation only. Preserve project rules and useful
history, consolidate duplicates, and check links and assets after moves.
Before deleting files or folders, explain what would go, why, and what would
be preserved. Wait for my approval.
```

For a documents-only review, ask for “L0 and relevant L1 sections only, no source access.” The assistant should identify the evidence recorded in the docs and leave live runtime status unverified.

### 3. Update status after completing work

```text
Use project-context-architect to update project documents from the changes
verified in this session. Check only affected sections and dependent summaries.
Replace stale facts; if no facts changed, leave the documents untouched.
```

For example, a verified fix should no longer appear as pending in the issue list or next steps. Deployment still needs its own evidence. A routine update does not require rereading every file or running a full handoff review.

### 4. Align product spec before coding (companion `product-grill`)

```text
Use product-grill to interview me one decision at a time with recommended defaults,
align on core user flows, hard constraints, Non-goals and acceptance criteria, then
write .architect/SPEC.md (and .architect/ROADMAP.md if multi-phase) and register it
in the project's existing context layout.
```

## Cross-platform relay

When you explicitly ask an agent on another platform to take over, it handles integration for the current task, using existing state and available work summaries. It checks relevant changes without requiring Git, role files or a repeated full acceptance review. When work overlaps, agree on file ownership and one integrator. Take turns editing shared files.

## What it creates or maintains

Project context defaults to `.architect/`; keep platform entry files such as `AGENTS.md` and the README at the root. Common responsibilities are:

| File | Responsibility |
|---|---|
| `AGENTS.md` or an existing equivalent | Working rules and what a new session reads first |
| `.architect/PROJECT_STATE.md` | Current status, active work, known issues and next steps |
| `.architect/ARCHITECTURE.md` | Current components, entry points, data flow and boundaries |
| `.architect/RUNBOOK.md` | Environment, startup, tests and troubleshooting |
| `.architect/DECISIONS.md` | Decision rationale worth preserving |
| `.architect/SPEC.md` (optional) | Product goal, core flows, scope/`Non-goals`, invariants and acceptance criteria |
| `.architect/ROADMAP.md` (optional) | Macro milestones and priority order (distinct from active tasks in `PROJECT_STATE.md`) |
| `.architect/PRODUCT.md` or an existing `PRODUCT_RULES.md` | Product behavior, UI contracts and permission boundaries |
| `.architect/history/` | Retired plans, reviews and status snapshots |

**L0** covers the working rules and current state. **L1** contains task-specific references. Reuse existing equivalents and create files only when they have content. Follow links into history when a decision or sign-off needs evidence.

The companion [`product-grill`](skills/product-grill/SKILL.md) clarifies requirements one decision at a time. After you confirm scope and acceptance criteria, it writes the product spec, adds a roadmap if needed and registers the documents in the project context.

Browse the [fictional project example](examples/bootstrap/) to see the document shapes. Its features and verification claims illustrate the format; they are not measured results.

## Boundaries

- **Checks are read-only by default.** Edits and archival must fall within your request. This skill manages project context, not business implementation.
- **Document checks do not certify facts.** Scripts check structure, links and some suspicious wording. Meaning, product intent and live runtime state still require appropriate evidence.
- **Installation does not take over a project.** The skill does not monitor repositories in the background, replace existing project protocols or install CI automatically. Request those changes in the relevant project when needed.

## Further use

Routine work uses incremental maintenance. For explicit scopes, use `BOOTSTRAP` to establish a context system, `REFACTOR` to consolidate it, or `CHECK` to inspect it.

- [Incremental maintenance](references/maintenance.md) · [Document and fact ownership](references/authority-model.md) · [Protocol & document templates](references/protocol-templates.md)
- [BOOTSTRAP](references/bootstrap.md) · [REFACTOR](references/refactor.md) · [CHECK](references/check.md) · [product-grill](skills/product-grill/SKILL.md)
- [Seven questions for a full handoff review](references/fresh-session-test.md)

Run from the skill directory with Python 3.10+ and the standard library. Replace `/path/to/project` and choose the command that fits the task.

```bash
# Check the authority documents
python -B scripts/check_project_context.py /path/to/project

# Review changes committed since the state page was last committed
python -B scripts/check_project_context.py /path/to/project --since-state

# Check existing documentation paths within the authorized scope
python -B scripts/check_project_context.py /path/to/project --audit-links .architect --audit-links docs --audit-links README.md --json
```

`--since-state` compares local commits. Review working-tree changes separately. Repeat `--audit-links` to limit the scan to selected paths. The report separates authority documents, additional link-only documents and unchecked outside-root references. Verify builds, running services and user acceptance independently.

[Results, configuration and CI](references/project-checks.md) · [Bulk move verification](references/project-checks.md#verify-a-tracked-move-batch)

For regression commands used to maintain this skill, see [scripts/README.md](scripts/README.md). The `verify_refactor.py` script accepts only refactored copies of the rehearsal fixture, not arbitrary projects.

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
