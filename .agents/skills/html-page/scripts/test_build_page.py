#!/usr/bin/env python3
"""Tests for build_page.py, run through its command-line interface.

Run: python3 -m unittest discover -s .agents/skills/html-page/scripts
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent / "build_page.py"
CONTENT = '<style>.note { color: var(--cat-1); }</style>\n<h1>Report</h1>\n<p class="note">Hello.</p>\n'


class BuildPageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = pathlib.Path(self.tmp.name).resolve()
        self.content = self.dir / "content.html"
        self.content.write_text(CONTENT)

    def tearDown(self):
        self.tmp.cleanup()

    def run_build(self, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True,
            text=True,
            env=env,
        )

    def build(self, target_args, name="page.html"):
        out = self.dir / name
        result = self.run_build(self.content, out, *target_args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"{out}\n")
        return out.read_text(), result

    def assert_common(self, page, target):
        self.assertEqual(page.splitlines()[0], f"<!-- html-page-target: {target} -->")
        self.assertIn('<p class="note">Hello.</p>', page)
        self.assertNotIn("<!-- CONTENT -->", page)
        self.assertNotIn("<!-- only:", page)
        self.assertNotIn("<!-- /only -->", page)
        for n in range(1, 7):
            self.assertIn(f"--cat-{n}:", page)

    def test_local_is_a_document_with_the_mode_toggle(self):
        page, _ = self.build(["--target", "local", "--title", "A <title>"])
        self.assert_common(page, "local")
        self.assertEqual(page.splitlines()[1], "<!doctype html>")
        self.assertIn("<title>A &lt;title&gt;</title>", page)
        self.assertIn('id="mode-toggle"', page)
        self.assertIn("html { background: var(--desk); }", page)
        self.assertIn("background: var(--noise), var(--bg);", page)
        self.assertIn("--cat-1: #2f62a8;", page)

    def test_artifact_is_a_fragment(self):
        page, _ = self.build(["--target", "artifact"])
        self.assert_common(page, "artifact")
        self.assertNotIn("<html", page)
        self.assertNotIn("<!doctype", page.lower())
        self.assertNotIn("<body", page)
        self.assertIn('id="mode-toggle"', page)

    def test_inline_is_a_transparent_document_on_host_variables(self):
        page, _ = self.build(["--target", "inline"])
        self.assert_common(page, "inline")
        self.assertEqual(page.splitlines()[1], "<!doctype html>")
        self.assertIn("<html", page)
        self.assertNotIn("mode-toggle", page)
        self.assertNotIn("max-width: var(--measure)", page)
        reset = re.search(r"html, body \{(.*?)\}", page, re.DOTALL)
        self.assertIsNotNone(reset, "inline page has no html, body reset")
        for rule in ("background: transparent", "margin: 0", "padding: 0", "max-width: none"):
            self.assertIn(rule, reset.group(1))
        for token, host in [
            ("--fg", "--foreground"),
            ("--surface", "--muted"),
            ("--accent", "--primary"),
            ("--link", "--primary"),
            ("--ok", "--success"),
            ("--warn", "--warning"),
            ("--danger", "--destructive"),
            ("--code-bg", "--code-background"),
            ("--bodyfont", "--font-sans"),
            ("--monofont", "--font-mono"),
            ("--muted", "--muted-foreground"),
            ("--cat-1", "--chart-1"),
            ("--cat-6", "--chart-6"),
        ]:
            self.assertRegex(page, rf"{token}: var\({host}, ", f"{token} does not map to {host}")
        # A token that reads its own name is a cycle, and the browser drops it.
        for token in re.findall(r"^\s*(--[a-z0-9-]+): var\(\1[,)]", page, re.MULTILINE):
            self.fail(f"{token} refers to itself")
        self.assertNotRegex(page, r"\b100vh\b|height: 100%")

    def test_default_output_lands_in_the_temp_dir(self):
        tmpdir = self.dir / "tmp"
        tmpdir.mkdir()
        env = dict(os.environ, TMPDIR=str(tmpdir))
        result = self.run_build(self.content, "--target", "local", "--title", "Arch Review: v2", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = pathlib.Path(result.stdout.strip())
        self.assertEqual(result.stdout.count("\n"), 1)
        self.assertTrue(out.is_absolute())
        self.assertEqual(out.parent, tmpdir.resolve())
        self.assertRegex(out.name, r"^arch-review-v2-\d{8}-\d{6}\.html$")
        self.assertTrue(out.read_text().startswith("<!-- html-page-target: local -->\n"))

    def test_default_name_without_a_title_uses_the_content_stem(self):
        env = dict(os.environ, TMPDIR=str(self.dir))
        result = self.run_build(self.content, "--target", "inline", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(pathlib.Path(result.stdout.strip()).name, r"^content-\d{8}-\d{6}\.html$")

    def test_output_inside_a_git_work_tree_exits_2(self):
        repo = self.dir / "repo"
        (repo / ".git").mkdir(parents=True)
        out = repo / "docs" / "page.html"
        result = self.run_build(self.content, out, "--target", "local")
        self.assertEqual(result.returncode, 2)
        self.assertIn("git work tree", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertFalse(out.exists())

    def test_content_with_a_document_shell_exits_2(self):
        for shell in ("<!DOCTYPE html>", '<html lang="en">', "<body>", "<head>"):
            with self.subTest(shell=shell):
                self.content.write_text(f"{shell}\n{CONTENT}")
                out = self.dir / "page.html"
                result = self.run_build(self.content, out, "--target", "local")
                self.assertEqual(result.returncode, 2)
                self.assertIn("body-level HTML only", result.stderr)
                self.assertFalse(out.exists())

    def test_content_with_header_and_html_words_builds(self):
        self.content.write_text("<header><h1>The html element</h1></header>\n<p>&lt;html&gt;</p>\n")
        page, _ = self.build(["--target", "artifact"])
        self.assertIn("<header>", page)

    def test_standalone_is_a_deprecated_alias_for_local(self):
        page, result = self.build(["--standalone", "--title", "T"])
        self.assertIn("--standalone is deprecated", result.stderr)
        self.assertEqual(page.splitlines()[0], "<!-- html-page-target: local -->")
        local, _ = self.build(["--target", "local", "--title", "T"], name="local.html")
        self.assertEqual(page, local)

    def test_standalone_conflicts_with_another_target(self):
        result = self.run_build(self.content, self.dir / "page.html", "--standalone", "--target", "inline")
        self.assertEqual(result.returncode, 2)
        self.assertIn("conflicts", result.stderr)

    def test_no_target_builds_an_artifact_fragment(self):
        page, result = self.build([])
        self.assertEqual(result.stderr, "")
        self.assertEqual(page.splitlines()[0], "<!-- html-page-target: artifact -->")
        self.assertNotIn("<html", page)


if __name__ == "__main__":
    unittest.main()
