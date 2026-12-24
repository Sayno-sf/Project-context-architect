"""Behavioral tests for one-to-one archive checks on local commits."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import check_moves


@unittest.skipUnless(shutil.which("git"), "Git unavailable")
class MoveChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "nested project"
        self.root.mkdir()
        self.moves = {"notes/设计.md": ".architect/history/old/设计.md",
                      "notes/a.png": ".architect/history/assets/a.png"}
        self.old = "# Note\n\n[design](a.png)\n\n[entry](../README.md#hello)\n"
        self.write("notes/设计.md", self.old)
        self.write("notes/a.png", b"\x00\xff")
        self.write("README.md", "# Hello")
        for cmd in (["init"], ["add", "."], ["commit", "-m", "initial"]):
            subprocess.run(["git", "-C", tmp.name, "-c", "commit.gpgsign=false",
                            "-c", "user.name=Check", "-c", "user.email=check@example.invalid",
                            "-c", f"core.hooksPath={self.root / 'no-hooks'}", *cmd],
                           check=True, capture_output=True)
        self.new = self.moves["notes/设计.md"]
        self.updated = ("> Historical artifact.\n> Not authoritative for current project behavior.\n\n"
                        + self.old.replace("(a.png)", "(../assets/a.png)").replace("../README", "../../../README"))
        for source, target in self.moves.items():
            (self.root / target).parent.mkdir(parents=True, exist_ok=True)
            (self.root / source).rename(self.root / target)
        self.write(self.new, self.updated)

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))

    def codes(self):
        result = check_moves.inspect_moves(self.root, "HEAD", self.moves)
        return {i["code"] for i in result["findings"]}

    def test_rebased_chinese_path_and_binary_match_without_writes(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        cmd = [sys.executable, "-B", check_moves.__file__, str(self.root), "--baseline-ref", "HEAD"]
        result = subprocess.run(cmd, input=json.dumps(self.moves).encode(), capture_output=True)
        self.assertEqual(0, result.returncode, result.stderr or result.stdout)
        self.assertEqual("PASS", json.loads(result.stdout)["mechanical_status"])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_wrong_but_existing_target_and_anchor(self):
        self.write(".architect/history/old/a.png", b"\x00\xff")
        self.write(self.new, self.updated.replace("../assets/a.png", "a.png"))
        self.assertIn("link-target-changed", self.codes())
        self.write(self.new, self.updated.replace("#hello", "#other"))
        self.assertIn("link-target-changed", self.codes())

    def test_link_swaps_and_code_example_mutation(self):
        a = 'See [A](one.md) and [B](two.md).'
        b = 'See [A](two.md) and [B](one.md).'
        self.assertNotEqual(check_moves.targets("d/x.md", a, {}), check_moves.targets("d/x.md", b, {}))
        for example in ("\x60%s\x60", "\x60\x60\x60md\n%s\n\x60\x60\x60"):
            self.assertNotEqual(check_moves.body(example % a), check_moves.body(example % b))
        self.assertNotEqual(check_moves.body('[A](one.md "A")'), check_moves.body('[A](one.md "B")'))

    def test_rejects_lost_body_changed_asset_or_incomplete_move(self):
        self.write(self.new, self.updated.replace("# Note", "# New"))
        self.write(self.moves["notes/a.png"], b"x")
        self.write("notes/设计.md", self.old)
        self.assertEqual({"source-still-present", "asset-changed", "body-review"}, self.codes())
        (self.root / self.new).unlink()
        self.assertIn("missing-destination", self.codes())

    def test_bad_paths_and_maps(self):
        for bad in ({"../a.md": "x.md"}, {"a.md": "b.md", "x.md": "b.md"},
                    {"a.md": "a.md"}, {"a.py": "b.py"}, {"a.md": "/dest.md"},
                    {"a.md": "b.png"}, {"absent.md": "c.md"}, []):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check_moves.inspect_moves(self.root, "HEAD", bad)
        with self.assertRaises(ValueError):
            json.loads('{"a.md":"b.md","a.md":"c.md"}', object_pairs_hook=check_moves.unique_map)
