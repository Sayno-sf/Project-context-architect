"""Real-project checker tests: scope, read-only behavior and review boundaries."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_project_context as checker


class ProjectChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="project-context-check-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "project"
        self.root.mkdir()
        self.write("AGENTS.md", "# Rules\n\n" + "\n\n".join(
            "## " + h + "\n\nRead [state](.architect/PROJECT_STATE.md#current-work)." for h in checker.PROTOCOL_SECTIONS))
        self.write(".architect/PROJECT_STATE.md", "# State\n\n" + "\n\n".join(
            "## " + h + "\n\nExplicit context." for h in checker.STATE_SECTIONS))

    def write(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def append(self, path, text):
        self.write(path, (self.root / path).read_text(encoding="utf-8") + "\n\n" + text)

    def codes(self, report):
        return {f["code"] for f in report["findings"]}

    def test_clean_project_does_not_claim_semantic_verification(self):
        report = checker.inspect(self.root)
        self.assertEqual("PASS", report["mechanical_status"])
        self.assertEqual("NOT_VERIFIED", report["semantic_status"])
        self.assertEqual(0, report["warnings"])

    def test_product_and_supplemental_scans_are_separate(self):
        self.write(".architect/PRODUCT.md", "[bad](missing.md)")
        self.write(".architect/architecture/UI.md", "# UI\n\n[open](../../docs/page.md#missing)")
        self.write("docs/page.md", "# Current\n\n`feature-a` deployed.")
        self.append(".architect/PROJECT_STATE.md", "`feature-a` pending.")
        self.write("data/private.md", "[bad](absent.md)")
        ordinary = checker.inspect(self.root)
        self.assertEqual(1, ordinary["errors"])
        self.assertIn(".architect/PRODUCT.md", ordinary["inspected_documents"])
        self.assertEqual([], ordinary["link_only_documents"])
        self.write(".architect/PRODUCT.md", "UI rules.")
        audit = checker.inspect(self.root, audit_links=[".architect", "docs", "docs/page.md"])
        self.assertEqual({"broken-anchor"}, self.codes(audit))
        self.assertEqual(3, audit["findings"][0]["line"])
        self.assertEqual({".architect/architecture/UI.md", "docs/page.md"},
                         set(audit["link_only_documents"]))
        self.assertEqual(ordinary["l0_chars"], audit["l0_chars"])
        self.assertEqual(3, audit["links"]["local"])
        self.assertEqual(3, audit["links"]["anchors"])
        self.assertEqual(0, checker.inspect(self.root)["errors"])

    def test_archive_links_do_not_turn_evidence_into_current_status(self):
        self.write("docs/archive/old.md", "# Original\n\n`change-x` pending.\n\n[broken](elsewhere.md)")
        self.write("docs/archive/assets/one.md", "[target](../old.md#original)")
        self.append(".architect/PROJECT_STATE.md", "`change-x` completed.")
        self.write("docs/archive/ignored.bin", "[x](not-real.md)")
        self.write("docs/archive/content.md", "[offsite](../../../outside.md#secret)")
        self.write("docs/other.md", "[no](absent.md)")
        files = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = checker.main([str(self.root), "--audit-links", "docs/archive",
                               "--audit-links", "docs/archive/assets", "--json"])
        report = json.loads(out.getvalue())
        self.assertEqual(1, rc)
        self.assertEqual(3, len(report["link_only_documents"]))
        self.assertEqual(1, report["links"]["outside"])
        self.assertEqual({"broken-link", "external-link-unchecked"}, self.codes(report))
        self.assertEqual(files, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_summary_bounds_external_warnings_without_hiding_errors(self):
        self.write("docs/batch.md", "[out](../../no.md)\n" * 20 + "[bad](no.md)\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(1, checker.main([str(self.root), "--audit-links", "docs"]))
        self.assertIn("17 more outside-root", output.getvalue())
        self.assertIn("broken-link docs/batch.md:21", output.getvalue())
        self.assertEqual(21, len(checker.inspect(self.root, audit_links=["docs"])["findings"]))

    def test_audit_rejects_bad_scope_and_incomplete_inventory(self):
        self.write("docs/a.md", "# Readme")
        self.write("docs/b.md", "Hello")
        self.write("docs/data.txt", "Ignored")
        for path in (".", "..", "absent", "docs/data.txt", str(self.root / "docs"),
                     "docs/../docs", ".git", ""):
            with self.subTest(path=path), self.assertRaises(ValueError):
                checker.inspect(self.root, audit_links=[path])
        with patch.object(checker, "MAX_AUDIT_FILES", 1), self.assertRaises(ValueError):
            checker.inspect(self.root, audit_links=["docs"])
        with patch.object(checker, "MAX_AUDIT_BYTES", 3), self.assertRaises(ValueError):
            checker.inspect(self.root, audit_links=["docs"])

    def test_audit_does_not_traverse_symlinks(self):
        outside = self.root.parent / "private"
        outside.mkdir()
        (outside / "a.md").write_text("private", encoding="utf-8")
        self.write("docs/safe.md", "OK")
        try:
            (self.root / "docs/other").symlink_to(outside, target_is_directory=True)
        except OSError:
            if sys.platform != "win32" or not shutil.which("pwsh"):
                self.skipTest("symlink creation not permitted")
            # Windows often allows directory junctions without developer mode.
            subprocess.run(["pwsh", "-NoProfile", "-Command",
                            "New-Item -ItemType Junction -Path ./project/docs/other "
                            "-Target (Resolve-Path -LiteralPath ./private).ProviderPath "
                            "-ErrorAction Stop | Out-Null"],
                           cwd=self.root.parent, check=True, capture_output=True, timeout=15)
            self.addCleanup((self.root / "docs/other").rmdir)
        with self.assertRaises(ValueError):
            checker.inspect(self.root, audit_links=["docs/other"])
        with self.assertRaises(ValueError):
            checker.inspect(self.root, audit_links=["docs"])

    def test_nonexistent_targets_and_nested_parentheses(self):
        self.write("docs/use (v2).md", "# 入口")
        self.write("docs/data(2).md", "# API")
        self.write("docs/read.md", "[A](<use (v2).md#入口>)\n[B](data(2).md#api)\n"
                   "`[C](absent.md)`\n[D](data(2).md#bad)\n[E](%2E%2E/%2E%2E/b.md)")
        report = checker.inspect(self.root, audit_links=["docs"])
        self.assertEqual(1, report["errors"])
        self.assertEqual({"broken-anchor", "external-link-unchecked"}, self.codes(report))
        self.assertEqual([4, 5], [i["line"] for i in report["findings"]])

    def test_new_options_are_opt_in_and_have_distinct_exit_codes(self):
        self.write("docs/data.md", "Example")
        with patch.object(checker, "git", side_effect=AssertionError("no git")):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(0, checker.main([str(self.root), "--audit-links", "docs"]))
            self.assertIn("link-only=1", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(2, checker.main([str(self.root), "--audit-links", "../private"]))
            self.assertEqual(2, checker.main([str(self.root), "--since-state"]))

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_since_state_is_scoped_to_committed_changes_and_never_proves_drift(self):
        def run(*args):
            subprocess.run(["git", "-C", str(self.root.parent), "-c", "commit.gpgsign=false",
                            "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                            "-c", f"core.hooksPath={self.root / 'no-hooks'}", *args],
                           capture_output=True, check=True)
        run("init")
        run("add", ".")
        run("commit", "-m", "start")
        self.assertEqual(0, checker.inspect(self.root, since_state=True)["warnings"])
        self.write("start.cmd", "echo started")
        self.write("docs/info.md", "docs")
        (self.root.parent / "outside.py").write_text("old", encoding="utf-8")
        run("add", ".")
        run("commit", "-m", "change")
        self.write("uncommitted.py", "modified")
        report = checker.inspect(self.root, since_state=True)
        self.assertEqual("PASS", report["mechanical_status"])
        self.assertEqual("NOT_VERIFIED", report["semantic_status"])
        self.assertEqual({"state-review"}, self.codes(report))
        self.assertEqual(["start.cmd"], report["since_state"]["sample"])
        self.assertEqual(1, report["since_state"]["count"])
        self.assertIsNone(checker.inspect(self.root)["since_state"])
        self.append(".architect/PROJECT_STATE.md", "Recorded.")
        run("add", "project/.architect/PROJECT_STATE.md")
        run("commit", "-m", "state")
        self.assertEqual(0, checker.inspect(self.root, since_state=True)["warnings"])

    def test_default_layout_does_not_fall_back_to_root_state(self):
        state = self.root / ".architect/PROJECT_STATE.md"
        self.write("PROJECT_STATE.md", state.read_text(encoding="utf-8"))
        state.unlink()
        report = checker.inspect(self.root)
        self.assertEqual("FAIL", report["mechanical_status"])
        self.assertNotIn("PROJECT_STATE.md", report["inspected_documents"])
        self.assertTrue(any(f["code"] == "document-unreadable" and
                            f["path"] == ".architect/PROJECT_STATE.md"
                            for f in report["findings"]))

    def test_default_optional_documents_are_scoped_to_architect(self):
        self.write("ARCHITECTURE.md", "[stale root link](ABSENT.md)")
        self.write("PROJECT_STATE.md", "Old current state without required sections.")
        self.write(".architect/history/old.md", "[historical link](ABSENT.md)")
        self.write(".architect/RUNBOOK.md", "## Run\n\nNo executable exists yet.")
        self.write(".architect/ARCHITECTURE.md", "Current design. [Run](RUNBOOK.md#run).")
        self.append(".architect/PROJECT_STATE.md", "[Rules](../AGENTS.md#new-session-protocol)")
        report = checker.inspect(self.root)
        self.assertEqual(0, report["errors"])
        self.assertEqual({"AGENTS.md", ".architect/PROJECT_STATE.md",
                          ".architect/ARCHITECTURE.md", ".architect/RUNBOOK.md"},
                         set(report["inspected_documents"]))
        self.append(".architect/RUNBOOK.md", "[broken](ABSENT.md)")
        self.assertIn("broken-link", self.codes(checker.inspect(self.root)))

    def test_read_only_and_no_recursive_inventory(self):
        self.write("data/private.md", "[broken](MISSING.md)")
        def snapshot():
            return {str(p.relative_to(self.root)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        report = checker.inspect(self.root)
        self.assertEqual(before, snapshot())
        self.assertNotIn("data/private.md", report["inspected_documents"])
        self.assertEqual(0, report["errors"])

    def test_default_scope_checks_existing_sprint(self):
        self.write(".architect/CURRENT_SPRINT.md", "## Acceptance\n\n[Required check](MISSING.md)")
        report = checker.inspect(self.root)
        self.assertEqual("FAIL", report["mechanical_status"])
        self.assertTrue(any(f["code"] == "broken-link" and
                            f["path"] == ".architect/CURRENT_SPRINT.md"
                            for f in report["findings"]))

    def test_default_scope_checks_optional_spec_and_roadmap(self):
        self.assertEqual(0, checker.inspect(self.root)["errors"])
        self.write(".architect/SPEC.md", "## Goal & Audience\n\nIntentional spec.\n\n## Core Flows\n\nFlow 1.")
        self.write(".architect/ROADMAP.md", "## Milestone Overview\n\nSee [Core Flows](SPEC.md#core-flows).")
        report = checker.inspect(self.root)
        self.assertEqual("PASS", report["mechanical_status"])
        self.assertTrue({".architect/SPEC.md", ".architect/ROADMAP.md"} <= set(report["inspected_documents"]))
        self.append(".architect/ROADMAP.md", "[Missing spec](MISSING.md)")
        broken = checker.inspect(self.root)
        self.assertEqual("FAIL", broken["mechanical_status"])
        self.assertTrue(any(f["code"] == "broken-link" and f["path"] == ".architect/ROADMAP.md"
                            for f in broken["findings"]))

    def test_default_scope_checks_top_level_subspecs_non_recursively(self):
        self.write(".architect/SPEC.md", "## Linked Sub-specs\n\n- [Auth](specs/auth.md)")
        self.write(".architect/specs/auth.md", "## Auth\n\nSee [SPEC](../SPEC.md#linked-sub-specs).")
        self.write(".architect/specs/nested/ignored.md", "[Broken](MISSING.md)")
        report = checker.inspect(self.root)
        self.assertEqual("PASS", report["mechanical_status"])
        self.assertIn(".architect/specs/auth.md", report["inspected_documents"])
        self.assertNotIn(".architect/specs/nested/ignored.md", report["inspected_documents"])
        self.append(".architect/specs/auth.md", "[Missing](MISSING.md)")
        broken = checker.inspect(self.root)
        self.assertEqual("FAIL", broken["mechanical_status"])
        self.assertTrue(any(f["code"] == "broken-link" and f["path"] == ".architect/specs/auth.md"
                            for f in broken["findings"]))

    def test_sample_config_preserves_default_document_coverage(self):
        sample = Path(checker.__file__).parent.parent / "examples/integration/context-check.json"
        shutil.copyfile(sample, self.root / ".architect/context-check.json")
        documents = {f".architect/{name}.md" for name in (
            "ARCHITECTURE", "RUNBOOK", "DECISIONS", "SPEC", "ROADMAP",
            "CONTEXT", "DOMAIN", "PRODUCT_RULES", "LEARNING_RULES", "CURRENT_SPRINT")}
        for name in documents:
            self.write(name, "## Required reference\n\n[Evidence](MISSING.md)")
        report = checker.inspect(self.root, ".architect/context-check.json")
        self.assertEqual("FAIL", report["mechanical_status"])
        self.assertEqual(documents, {f["path"] for f in report["findings"]
                                     if f["code"] == "broken-link"})
        self.assertEqual(set(checker.inspect(self.root)["inspected_documents"]),
                         set(report["inspected_documents"]))

    def test_explicit_documents_remain_the_complete_scope(self):
        self.write(".architect/RUNBOOK.md", "[Not in this scope](MISSING.md)")
        self.write("docs/operations.md", "[Required check](MISSING.md)")
        documents = {"AGENTS.md": checker.PROTOCOL_SECTIONS,
                     ".architect/PROJECT_STATE.md": checker.STATE_SECTIONS,
                     "docs/operations.md": []}
        self.write(".architect/context-check.json", json.dumps({"documents": documents}))
        report = checker.inspect(self.root, ".architect/context-check.json")
        self.assertEqual(set(documents), set(report["inspected_documents"]))
        self.assertEqual({"docs/operations.md"}, {f["path"] for f in report["findings"]
                                                if f["code"] == "broken-link"})

    def test_required_atx_headings_accept_tabs_closing_hashes_and_indent(self):
        state = self.root / ".architect/PROJECT_STATE.md"
        original = state.read_text(encoding="utf-8")
        for title in ("## Current Work ##", "##\tCurrent Work", "   ## Current Work"):
            with self.subTest(title=title):
                state.write_text(original.replace("## Current Work", title), encoding="utf-8")
                self.assertEqual([], checker.inspect(self.root)["findings"])

    def test_inline_link_heading_uses_label_and_keeps_collision_numbering(self):
        self.write("docs/guide.md",
                   '## [Deploy guide](https://example.invalid/deploy "Runbook")\n'
                   '## Deploy guide\n'
                   '## Deploy guide-1\n')
        self.append("AGENTS.md", "\n".join(
            f"[Guide](docs/guide.md#{slug})"
            for slug in ("deploy-guide", "deploy-guide-1", "deploy-guide-1-1")))
        self.assertEqual([], checker.inspect(self.root)["findings"])
        self.append("AGENTS.md", "[Invalid](docs/guide.md#deploy-guide-2)")
        self.assertIn("broken-anchor", self.codes(checker.inspect(self.root)))

    def test_fence_ends_only_at_a_valid_closing_marker(self):
        for char, other in (("~", "`"), ("`", "~")):
            with self.subTest(delimiter=char):
                self.write(".architect/DECISIONS.md",
                           f"{char * 4}text\n"
                           f"{other * 5}\n"
                           f"{char * 3}\n"
                           f"{char * 4}python\n"
                           "[Inside fence](missing-example.md)\n"
                           f"  {char * 5} \t\n"
                           "[After fence](missing-real.md)\n")
                findings = checker.inspect(self.root)["findings"]
                self.assertEqual(
                    [("broken-link", "Missing target: missing-real.md")],
                    [(f["code"], f["message"]) for f in findings])

    def test_missing_entry_and_missing_section(self):
        (self.root / "AGENTS.md").unlink()
        p = self.root / ".architect/PROJECT_STATE.md"
        self.write(p.relative_to(self.root), p.read_text(encoding="utf-8").replace("## Current Work", "### Current Work"))
        self.assertTrue({"document-unreadable", "required-section"} <= self.codes(checker.inspect(self.root)))

    def test_empty_section_rejected(self):
        self.write(".architect/PROJECT_STATE.md", "\n".join("## " + h for h in checker.STATE_SECTIONS))
        self.assertIn("empty-section", self.codes(checker.inspect(self.root)))

    def test_link_and_anchor_errors(self):
        self.append("AGENTS.md", "[file](MISSING.md)\n[section](.architect/PROJECT_STATE.md#gone)")
        self.assertTrue({"broken-link", "broken-anchor"} <= self.codes(checker.inspect(self.root)))

    def test_protocol_import_checked(self):
        self.append("AGENTS.md", "@MISSING.md")
        self.assertIn("broken-import", self.codes(checker.inspect(self.root)))

    def test_heading_anchor_suffix_does_not_collide(self):
        cases = (
            (("Setup", "Setup", "Setup-1"), "setup-1-1", "setup-2"),
            (("Setup", "Setup-1", "Setup"), "setup-2", "setup-1-1"),
        )
        for headings, valid, invalid in cases:
            with self.subTest(headings=headings):
                self.write("docs/moved.md", "\n\n".join(f"## {heading}" for heading in headings))
                self.write(".architect/RUNBOOK.md", f"[Moved section](../docs/moved.md#{valid})")
                self.assertEqual(0, checker.inspect(self.root)["errors"])
                self.append(".architect/RUNBOOK.md", f"[Missing section](../docs/moved.md#{invalid})")
                self.assertIn("broken-anchor", self.codes(checker.inspect(self.root)))

    def test_explicit_html_anchors_do_not_renumber_headings(self):
        self.write("docs/evidence.md", '<a id="setup-1"></a>\n\n## Setup\n\n## Setup')
        self.append(".architect/PROJECT_STATE.md", "[Evidence](../docs/evidence.md#setup-1)")
        self.assertEqual(0, checker.inspect(self.root)["errors"])
        self.append(".architect/PROJECT_STATE.md", "[Missing](../docs/evidence.md#setup-2)")
        self.assertIn("broken-anchor", self.codes(checker.inspect(self.root)))

    def test_explicit_html_anchor_is_valid(self):
        self.write("docs/evidence.md", '<a id="restart-verified"></a>\n## 已核验\nEvidence.')
        self.append(".architect/PROJECT_STATE.md", "[Evidence](../docs/evidence.md#restart-verified)")
        self.assertEqual(0, checker.inspect(self.root)["errors"])

    def test_custom_renderer_anchor_requires_review_not_false_error(self):
        self.write("docs/evidence.md", "## Restart {#custom-id}\nEvidence.")
        self.append(".architect/PROJECT_STATE.md", "[Evidence](../docs/evidence.md#custom-id)")
        report = checker.inspect(self.root)
        self.assertEqual(0, report["errors"])
        self.assertIn("anchor-unverified", self.codes(report))

    def test_neighbor_link_is_not_read(self):
        external = self.root.parent / "external.md"
        external.write_text("private", encoding="utf-8")
        self.append("AGENTS.md", "[external](../external.md#hidden)")
        reader = checker.read_document
        def scoped_read(path):
            self.assertTrue(path.resolve().is_relative_to(self.root))
            return reader(path)
        with patch.object(checker, "read_document", side_effect=scoped_read):
            report = checker.inspect(self.root)
        self.assertIn("external-link-unchecked", self.codes(report))
        self.assertEqual(0, report["errors"])

    def test_custom_names_and_chinese_headings(self):
        (self.root / "AGENTS.md").unlink()
        (self.root / ".architect/PROJECT_STATE.md").unlink()
        self.write("CLAUDE.md", "## 协作协议\n\n遵循用户要求。")
        self.write("docs/状态.md", "## 当前工作\n\n等待验收。")
        cfg = {"protocol": "CLAUDE.md", "state": "docs/状态.md", "documents": {
            "CLAUDE.md": ["协作协议"], "docs/状态.md": ["当前工作"]}}
        self.write("context-check.json", json.dumps(cfg))
        self.assertEqual(0, checker.inspect(self.root, "context-check.json")["errors"])

    def test_vendored_scripts_and_sample_config_work_without_skill_path(self):
        scripts = Path(checker.__file__).parent
        target = self.root / ".architect/tools"
        target.mkdir(parents=True)
        for name in ("check_project_context.py", "document_checks.py"):
            shutil.copyfile(scripts / name, target / name)
        shutil.copyfile(scripts.parent / "examples/integration/context-check.json", self.root / ".architect/context-check.json")
        result = subprocess.run([sys.executable, "-B", str(target / "check_project_context.py"),
                                 str(self.root), "--config", ".architect/context-check.json", "--json"],
                                cwd=self.root.parent, capture_output=True, text=True, encoding="utf-8", timeout=15)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("PASS", json.loads(result.stdout)["mechanical_status"])

    def test_config_cannot_escape_scope(self):
        self.write("context-check.json", json.dumps({"protocol": "../OTHER.md"}))
        with self.assertRaises(ValueError):
            checker.inspect(self.root, "context-check.json")

    def test_unknown_config_key_rejected(self):
        self.write("context-check.json", '{"limtis": {}}')
        with self.assertRaises(ValueError):
            checker.inspect(self.root, "context-check.json")

    def test_bloat_is_warning_even_with_few_lines(self):
        self.append(".architect/PROJECT_STATE.md", "长段落" * 5000)
        report = checker.inspect(self.root)
        self.assertEqual(0, report["errors"])
        self.assertIn("state-size", self.codes(report))

    def test_diary_and_repeated_paragraph(self):
        paragraph = "This is repeated implementation detail. " * 5
        self.append(".architect/PROJECT_STATE.md", paragraph + "\n\n" + paragraph)
        self.append(".architect/PROJECT_STATE.md", "\n".join(f"2026-10-{i:02} delivered another change" for i in range(1, 7)))
        self.assertTrue({"delivery-diary", "repeated-paragraph"} <= self.codes(checker.inspect(self.root)))

    def test_opposing_status_is_review_only_with_line_evidence(self):
        self.append(".architect/PROJECT_STATE.md", "`index-migration` 已完成。\n`index-migration` 未完成。")
        report = checker.inspect(self.root)
        self.assertEqual(0, report["errors"])
        item = next(f for f in report["findings"] if f["code"] == "status-review")
        self.assertIn("environment", item["message"])
        self.assertIn("index-migration", (self.root / item["path"]).read_text(encoding="utf-8").splitlines()[item["line"] - 1])

    def test_fences_and_negation_do_not_create_completed_status(self):
        self.append(".architect/PROJECT_STATE.md", "`index-migration` not yet completed.\n\n```\n`index-migration` completed.\n```")
        self.assertNotIn("status-review", self.codes(checker.inspect(self.root)))

    def test_different_environments_are_never_automatic_errors(self):
        self.append(".architect/PROJECT_STATE.md", "Personal `feature-one` deployed.\nTrial `feature-one` pending.")
        report = checker.inspect(self.root)
        self.assertEqual(0, report["errors"])
        self.assertEqual("NOT_VERIFIED", report["semantic_status"])

    def test_cli_exit_codes_and_json(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(0, checker.main([str(self.root), "--json"]))
        self.assertEqual("NOT_VERIFIED", json.loads(output.getvalue())["semantic_status"])
        self.append(".architect/PROJECT_STATE.md", "X" * 13000)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, checker.main([str(self.root)]))
            self.assertEqual(1, checker.main([str(self.root), "--strict-warnings"]))
            self.assertEqual(2, checker.main([str(self.root), "--config", "absent.json"]))
        self.append("AGENTS.md", "[missing](ABSENT.md)")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(1, checker.main([str(self.root)]))

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_baseline_growth_and_subdirectory_root(self):
        def run(*args):
            subprocess.run(["git", "-C", str(self.root), "-c", "commit.gpgsign=false",
                            "-c", f"core.hooksPath={self.root / 'no-hooks'}", *args], check=True, capture_output=True)
        run("init")
        nested = self.root / "nested"
        nested.mkdir()
        for name in ("AGENTS.md", ".architect/PROJECT_STATE.md"):
            (nested / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root / name, nested / name)
        run("add", ".")
        run("-c", "user.name=Context Test", "-c", "user.email=test@example.invalid", "commit", "-m", "baseline")
        self.append(".architect/PROJECT_STATE.md", "Growth content. " * 400)
        report = checker.inspect(self.root, baseline_ref="HEAD")
        self.assertIn("document-growth", self.codes(report))
        self.assertEqual(40, len(report["baseline_commit"]))
        self.assertEqual(0, checker.inspect(nested, baseline_ref="HEAD")["metrics"][".architect/PROJECT_STATE.md"]["growth_chars"])
        with self.assertRaises(ValueError):
            checker.inspect(self.root, baseline_ref="does-not-exist")


if __name__ == "__main__":
    unittest.main()
