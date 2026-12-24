# Real-project checks

Read this when configuring custom filenames/headings, integrating project-local/CI checks, or running independent handoff acceptance. Routine single-category updates follow `SKILL.md` directly (using [maintenance.md](maintenance.md) only for multi-category impact, renames, or relay); configuration and integration below are optional, not prerequisites for writing authority. The checker is read-only. Do not install hooks or alter CI during read-only CHECK.

## Run without installing into the project

From this skill's directory:

```bash
python -B scripts/check_project_context.py /path/to/project
python -B scripts/check_project_context.py /path/to/project --json
python -B scripts/check_project_context.py /path/to/project --baseline-ref HEAD
```

By default the checker reads only the configured authority documents and local Markdown link targets needed for anchor validation. It does not scan source, history or data trees recursively, access the network, run project commands, fetch Git refs, or write files. Outside-root links/imports are reported as unchecked and are not followed. Local symlinks cannot extend scope outside the project.

Its configured scan is separate from the agent's reading scope: consume the compact result and inspect relevant findings, not every scanned document. Run once after a batch when useful or required, not after each write. Existing unrelated findings do not authorize cleanup; report them separately from the result of a bounded update. A failing configured scan still cannot be reported as PASS.

Defaults require root `AGENTS.md` and `.architect/PROJECT_STATE.md` with this skill's English H2 section names. Inside `.architect/`, existing `ARCHITECTURE.md`, `RUNBOOK.md`, `DECISIONS.md`, `SPEC.md`, `ROADMAP.md`, `CONTEXT.md`, `DOMAIN.md`, `PRODUCT.md`, `PRODUCT_RULES.md`, `LEARNING_RULES.md`, `CURRENT_SPRINT.md`, and top-level `.architect/specs/*.md` sub-specs (non-recursive) are also checked; their absence is not an error. There is no automatic fallback to a root state file. Explicit configurations can name different files/headings; all paths are relative to the project root, even when the config is stored in `.architect/`.

## Optional review scopes

Use only for the requested scope. These flags work with defaults and explicit `documents`. Neither changes the owner list or installs anything.

```bash
python -B scripts/check_project_context.py /path/to/project --since-state --json
python -B scripts/check_project_context.py /path/to/project --audit-links .architect --audit-links docs --audit-links README.md --json
```

- **`--since-state`** needs local Git history. It compares the last commit touching the configured state path with HEAD for the selected project, counting net changed non-Markdown paths and sampling up to 12 names. Review `state-review` against the relevant owners. This signal omits working changes, history before a later documentation edit and changes reverted by HEAD. Check the working tree separately if in scope. It cannot establish staleness, deployment or acceptance. Missing history is an invocation error. `--baseline-ref` still measures document growth independently.
- **`--audit-links PATH`** adds a project-relative Markdown file or a documentation subtree recursively. Repeat for affected referrers, including archive directories. Only pass directories authorized for this review. An explicit `.`, absolute paths, parent traversal, redirects, VCS metadata, missing inputs or oversized inventories fail closed. Limits are 10,000 entries, 1,500 additional Markdown documents and 32 MiB total additional document bytes. Each document is limited to 2,000,000 bytes. Use narrower paths for large trees. No repository-wide discovery. Linked targets are checked for existence and Markdown anchors as needed, without recursively auditing their bodies.
- In JSON, `inspected_documents` lists authority documents. `link_only_documents` lists additional Markdown successfully read for links and imports only, excluded from current-state, growth and duplicate checks. `links` counts local destinations (including missing ones), Markdown fragment checks and outside-root destinations left unchecked. Line numbers locate findings. The terminal summary shows at most three outside-root link examples. JSON preserves all locations. Web URLs are not tested. Review warnings such as unsupported link syntax, even when mechanical status is PASS.
- For moves, verify target identity and content separately per [relocation checks](refactor.md#check-relocations). Do not run the fixture verifier on a real project.

## Verify a tracked move batch

For a one-to-one archive migration with a matching local Git baseline, pipe the in-memory old → new path map as UTF-8 JSON to the optional `scripts/check_moves.py`. Run from the skill folder. Use a locally resolved commit from **before** the moves. The tool does not create a map or write files.

```bash
echo '{"docs/old.md":".architect/history/old.md"}' | python -B scripts/check_moves.py /path/to/project --baseline-ref HEAD
```

JSON keys and values are distinct, forward-slash project paths. Pass only authorized tracked documents and their assets (Markdown, HTML, PDF, PNG, JPEG, GIF, WebP, SVG). The script needs `check_project_context.py` and `document_checks.py` beside it. The normal checker still requires just its original two files.

- Compare the original Git blobs with the working files. Check source absence, destination presence, exact non-Markdown bytes, retained Markdown body and ordered link destinations, including fragments. Rebased links and a leading historical blockquote are allowed. A different file with the same basename is a review finding even if it exists.
- Exit `0` covers only the supplied pairs. `1` requests review of named differences, including intentional condensation, pointer changes to merged indexes or Git line-ending conversions. Inspect the diff and account for each. `2` means unusable input, limits or baseline. The same file/byte limits as the extra link scan apply per side. The JSON input is capped at 2,000,000 bytes.
- It cannot prove map completeness, deletion permission, preservation of pre-existing uncommitted edits, merged content, generated consumers or Markdown beyond the supported subset. Check those independently. Without a matching commit, compare against the actual pre-edit inventory. Run the link scan on inbound referrers as well. Never lower the baseline or omit a failed pair just to get PASS.

## Configuration

Configuration is opt-in via `--config`; there is no hidden auto-discovery. Paths are relative to the project root and must remain within it. Copy and adapt the [sample config](../examples/integration/context-check.json) only when integration is requested. The sample omits `documents` to retain default document discovery. A supplied `documents` map replaces the entire scan list; include every authority document intended for checking. For example, a Chinese project with only an entry and state document can use:

```json
{
  "protocol": "CLAUDE.md",
  "state": ".architect/项目状态.md",
  "documents": {
    "CLAUDE.md": ["协作协议", "维护协议"],
    ".architect/项目状态.md": ["项目", "当前工作", "已实现", "已知问题", "下一步", "交接"]
  },
  "limits": {"state_chars": 12000, "l0_chars": 16000, "growth_chars": 2000, "growth_ratio": 0.3}
}
```

`documents` maps each required document to required, nonempty H2 headings; an empty list still checks existence, content and links. Include the protocol and state paths, and add entries such as `".architect/RUNBOOK.md": []` when those documents should be checked. A link by itself does not add a document to the authority scan. Use `inspected_documents` in the JSON result to verify coverage. Existing copied configs with a two-file `documents` map remain limited to those files: remove the map to use defaults, or expand it while preserving custom names/headings. Do not remove meaningful checks just to make an existing defect pass.

Limits are review thresholds, not universal document-size targets. Growth warns only when both absolute and proportional thresholds are exceeded. `--baseline-ref` must resolve locally; omitted means no growth comparison. Use the PR base commit in CI; HEAD on a checked-out PR would compare the file to itself.

## Interpret the result

- **Errors:** missing/unreadable documents, missing/duplicate/empty required sections, missing local targets, broken ATX/explicit HTML anchors and missing local `@file.md` imports.
- **Review warnings:** large L0/state text, substantial growth, repeated paragraphs, multiple date-led state entries, a shared backticked identifier with pending/completed language, or unsupported/outside-root links. Heuristics may miss synonyms or flag legitimate environment differences. They never authorize automated rewriting.
- **Unverified:** factual truth, semantic consistency, intended product behavior, live deployment and whether the agent platform actually loads a convention file. The result always includes `semantic_status: NOT_VERIFIED`.

Exit code `0` means no mechanical errors, `1` means errors, and `2` means an invocation/configuration/baseline failure. Warnings do not block by default; `--strict-warnings` makes them exit `1` as well. JSON is printed to stdout without creating a report file. The Markdown subset is inline links, ATX headings and explicit HTML id/name anchors; reference-style links, custom renderer anchors and unusual syntax require manual verification.

## Project-local integration

When authorized, copy both `scripts/check_project_context.py` and `scripts/document_checks.py` together to a project-owned tools directory (for example `.architect/tools/`), preserving their filenames. Record the skill version in the project's existing tool provenance or runbook. Store the adapted sample config in `.architect/context-check.json`; its document paths stay relative to the project root. Runtime checks then need neither this skill nor its installation path.

Put the exact command in the project's runbook, and reference it from its completion protocol:

```bash
python -B .architect/tools/check_project_context.py . --config .architect/context-check.json
```

Use this as a pre-commit **manual command** unless installing a hook is specifically requested. Do not overwrite an existing hook or change `core.hooksPath` merely to enable context checks. The command inspects the working tree, not the Git index; CI validates the committed snapshot.

Merge the [CI example](../examples/integration/context-check.yml) into the existing workflow when CI integration is requested. It checks the PR base for growth and intentionally starts without strict warnings. It assumes the two scripts have been copied to `.architect/tools/` and the config adapted. CI running is not equivalent to merge enforcement; required-check settings must be configured separately under the user's authorized repository policy.

Before recording integration as active, run the exact project command, verify the workflow parses, and confirm a CI run after publication. Mark unavailable CI/platform verification explicitly. Do not add this integration to adjacent projects outside the request.

## Handoff acceptance

For full handoff acceptance, answer all seven questions in [fresh-session-test.md](fresh-session-test.md) from the scoped documents with citations. Review warnings against their subject, environment and evidence; do not declare GOOD while material conflicts remain. A routine update checks only affected answers and does not claim full acceptance.

For independent acceptance, give a separate authorized session only the project snapshot, the task and the skill, without the author's expected answers. Ask it to locate current work, constraints, entry points and stop conditions and to report contradictions without editing. Record observed answers and source locations. If independent execution was not performed, report document-only self-check instead. Do not infer agent behavior from unit-test success.
