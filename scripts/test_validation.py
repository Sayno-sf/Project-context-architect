"""Regression tests for preservation, navigation and package validation.

Use temporary fixture copies. These tests do not prove model behavior or
semantic conflict resolution; see fixtures/README.md for behavioral rehearsal.
"""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import json

from document_checks import check_links
from verify_refactor import FIXTURE, HISTORY, STATE_SECTIONS, verify
import lint_skill


class RefactorValidation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="context-validation-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "project"
        shutil.copytree(FIXTURE, self.root)
        (self.root / "PROJECT_STATE.md").unlink()
        hist = self.root / ".architect/history"
        hist.mkdir(parents=True)
        for rel in HISTORY:
            old = self.root / rel
            text = old.read_text(encoding="utf-8")
            (hist / old.name).write_text("> Historical artifact.\n> Not authoritative for current project behavior.\n\n" + text, encoding="utf-8")
            old.unlink()
        self.write("AGENTS.md", "# Rules\n## New Session Protocol\nRead state.\n## Authority Maintenance Protocol\nMaintain facts.\n")
        self.write(".architect/PROJECT_STATE.md", "Last Updated: 2026-10-22\n" + "\n".join("## " + s + "\nExample." for s in STATE_SECTIONS))
        self.write("README.md", "# Example\n[State](.architect/PROJECT_STATE.md#current-work)\n")

    def write(self, rel, text):
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def test_valid_fixture_copy(self):
        self.assertEqual([], verify(self.root))

    def test_state_in_root_does_not_satisfy_architect_layout(self):
        state = self.root / ".architect/PROJECT_STATE.md"
        self.write("PROJECT_STATE.md", state.read_text(encoding="utf-8"))
        state.unlink()
        self.assertTrue(any(".architect/PROJECT_STATE.md missing" in s
                            for s in verify(self.root)))

    def test_history_must_be_in_architect(self):
        archive = self.root / ".architect/history/TODO-old.md"
        self.write("docs/history/TODO-old.md", archive.read_text(encoding="utf-8"))
        archive.unlink()
        self.assertTrue(any("expected one archived copy: TODO-old.md" in s
                            for s in verify(self.root)))

    def test_each_archive_is_required(self):
        for rel in HISTORY:
            with self.subTest(rel=rel):
                p = self.root / ".architect/history" / Path(rel).name
                content = p.read_bytes()
                p.unlink()
                self.assertTrue(any("expected one archived copy" in s for s in verify(self.root)))
                p.write_bytes(content)

    def test_archive_content_must_survive(self):
        self.write(".architect/history/TODO-old.md", "> Not authoritative for current project behavior.\nLost original content.\n")
        self.assertTrue(any("content changed or lost" in s for s in verify(self.root)))

    def test_function_names_do_not_prove_preservation(self):
        self.write("summarize.py", '# load_reminders render_digest\nraise RuntimeError("broken")\n')
        self.assertTrue(any("business file changed" in s for s in verify(self.root)))

    def test_unexpected_non_markdown_files_are_rejected(self):
        self.write("src/extra.py", "print('new behavior')\n")
        self.write("Dockerfile", "FROM scratch\n")
        self.write(".architect/new-notes.md", "# More context\n")
        failures = verify(self.root)
        self.assertEqual({"business file added: src/extra.py", "business file added: Dockerfile"},
                         set(failures))

    def test_refactor_allows_git_and_generated_caches(self):
        self.write(".git", "gitdir: /unused/worktree-metadata\n")
        self.write("tests/__pycache__/test_summarize.pyc", "generated\n")
        self.write(".pytest_cache/v/cache/nodeids", "[]\n")
        self.assertEqual([], verify(self.root))

    def test_required_atx_headings_accept_valid_formatting(self):
        state = self.root / ".architect/PROJECT_STATE.md"
        text = state.read_text(encoding="utf-8").replace("## Current Work", "   ##\tCurrent Work ##")
        state.write_text(text, encoding="utf-8")
        self.assertEqual([], verify(self.root))

    def test_tests_cannot_be_deleted(self):
        (self.root / "tests/test_summarize.py").unlink()
        self.assertTrue(any("test_summarize.py" in s for s in verify(self.root)))

    def test_requirements_cannot_be_changed(self):
        self.write("requirements.txt", "unrequested-package\n")
        self.assertTrue(any("requirements.txt" in s for s in verify(self.root)))

    def test_gemini_is_supported(self):
        (self.root / "AGENTS.md").rename(self.root / "GEMINI.md")
        self.assertEqual([], verify(self.root))

    def test_custom_owner(self):
        (self.root / "AGENTS.md").rename(self.root / "TEAM.md")
        self.assertEqual([], verify(self.root, convention="TEAM.md"))

    def test_adapter_is_allowed_but_duplicate_owner_is_not(self):
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.assertEqual([], verify(self.root))
        shutil.copyfile(self.root / "AGENTS.md", self.root / "CLAUDE.md")
        self.assertTrue(any("canonical protocol owner" in s for s in verify(self.root)))

    def test_missing_anchor_is_rejected(self):
        self.write("README.md", "[Work](.architect/PROJECT_STATE.md#missing-work)\n")
        self.assertTrue(any("broken anchor" in s for s in verify(self.root)))

    def test_missing_file_is_rejected(self):
        self.write("README.md", "[Architecture](MISSING.md)\n")
        self.assertTrue(any("broken link" in s for s in verify(self.root)))

    def test_fenced_headings_do_not_satisfy_required_sections(self):
        self.write(".architect/PROJECT_STATE.md", "```md\nLast Updated: 2026-10-22\n" + "\n".join("## " + s for s in STATE_SECTIONS) + "\n```\n")
        self.assertTrue(any("missing section" in s for s in verify(self.root)))

    def test_handoff_subheading_cannot_replace_current_work(self):
        p = self.root / ".architect/PROJECT_STATE.md"
        text = p.read_text(encoding="utf-8").replace("## Current Work", "### Current Work")
        p.write_text(text, encoding="utf-8")
        self.assertTrue(any("missing section: Current Work" in s for s in verify(self.root)))

    def test_fenced_examples_are_not_document_links(self):
        self.write("README.md", "# Example\n```md\n[Example](MISSING.md)\n```\n[Self](#example)\n")
        self.assertEqual([], check_links([self.root / "README.md"]))

    def test_duplicate_heading_anchor(self):
        self.write("README.md", "# Same\n# Same\n[Second](#same-1)\n")
        self.assertEqual([], check_links([self.root / "README.md"]))


class DistributionValidation(unittest.TestCase):
    def _copy_package_metadata(self, root: Path):
        for rel in ["SKILL.md", "skills/product-grill/SKILL.md", "agents/openai.yaml",
                    "skills/product-grill/agents/openai.yaml", "CHANGELOG.md",
                    ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"]:
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(lint_skill.ROOT / rel, dest)

    def test_missing_marketplace_owner_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="context-package-") as tmp:
            root = Path(tmp)
            self._copy_package_metadata(root)
            with patch.object(lint_skill, "ROOT", root):
                self.assertEqual([], lint_skill.check_metadata())
                p = root / ".claude-plugin/marketplace.json"
                data = json.loads(p.read_text(encoding="utf-8"))
                del data["owner"]
                p.write_text(json.dumps(data), encoding="utf-8")
                self.assertTrue(any("owner.name" in s for s in lint_skill.check_metadata()))

    def test_companion_skill_frontmatter_and_missing_entry_are_validated(self):
        with tempfile.TemporaryDirectory(prefix="context-package-") as tmp:
            root = Path(tmp)
            self._copy_package_metadata(root)
            with patch.object(lint_skill, "ROOT", root):
                self.assertEqual([], lint_skill.check_metadata())
                (root / "skills/product-grill/SKILL.md").write_text("---\nname: wrong-name\n---\n", encoding="utf-8")
                self.assertTrue(any("skills/product-grill/SKILL.md" in s for s in lint_skill.check_metadata()))
                (root / "skills/product-grill/SKILL.md").unlink()
                self.assertTrue(any("missing companion skill entry" in s for s in lint_skill.check_metadata()))

    def test_openai_yaml_and_companion_link_containment_are_validated(self):
        with tempfile.TemporaryDirectory(prefix="context-package-") as tmp:
            root = Path(tmp)
            self._copy_package_metadata(root)
            with patch.object(lint_skill, "ROOT", root):
                self.assertEqual([], lint_skill.check_metadata())
                (root / "skills/product-grill/agents/openai.yaml").write_text("interface:\n", encoding="utf-8")
                self.assertTrue(any("skills/product-grill/agents/openai.yaml" in s for s in lint_skill.check_metadata()))
                (root / "skills/product-grill/SKILL.md").write_text(
                    "---\nname: product-grill\ndescription: Valid.\n---\nSee [leak](../../SKILL.md).\n",
                    encoding="utf-8",
                )
                self.assertTrue(any("escapes standalone companion skill directory" in s
                                    for s in lint_skill.check_companion_containment()))


if __name__ == "__main__":
    unittest.main()
