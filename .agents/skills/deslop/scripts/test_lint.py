#!/usr/bin/env python3
"""Tests for lint.py, run through its command-line interface.

Run: python3 -m unittest discover -s <this directory>
"""
import os
import subprocess
import sys
import tempfile
import unittest

LINT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lint.py")


def run_lint(*args, stdin=""):
    return subprocess.run(
        [sys.executable, LINT, *args],
        input=stdin.encode("utf-8"),
        capture_output=True,
        check=False,
    )


class LintTest(unittest.TestCase):
    def lint_stdin(self, text):
        result = run_lint(stdin=text)
        return result.returncode, result.stdout.decode("utf-8").splitlines()

    def test_clean_text_exits_zero_with_no_output(self):
        code, lines = self.lint_stdin("The loader parses the file.\n")
        self.assertEqual(code, 0)
        self.assertEqual(lines, [])

    def test_ai_vocabulary_is_whole_word_and_case_insensitive(self):
        code, lines = self.lint_stdin("We DELVE into the topic.\nA delved shelf.\n")
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("<stdin>:1:4: rule 7:"), lines[0])

    def test_every_listed_vocabulary_word_is_flagged(self):
        words = (
            "additionally crucial delve enduring enhance fostering garner "
            "interplay intricate landscape pivotal showcase tapestry "
            "testament underscore vibrant"
        ).split()
        for word in words:
            with self.subTest(word=word):
                code, lines = self.lint_stdin(f"The {word} part.\n")
                self.assertEqual(code, 1)
                self.assertEqual(len(lines), 1)
                self.assertIn("rule 7", lines[0])

    def test_em_dash_is_flagged_with_column(self):
        code, lines = self.lint_stdin("It works — mostly.\n")
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].startswith("<stdin>:1:10: rule 13:"), lines[0])

    def test_en_dash_is_flagged_as_a_dash_but_not_in_a_numeric_range(self):
        code, lines = self.lint_stdin("Pages 3–5 cover it.\n")
        self.assertEqual((code, lines), (0, []))
        code, lines = self.lint_stdin("It works – mostly.\n")
        self.assertEqual(code, 1)
        self.assertIn("rule 13", lines[0])

    def test_each_curly_quote_is_flagged(self):
        code, lines = self.lint_stdin("“don’t” ‘no’\n")
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 5)
        self.assertTrue(all("rule 19" in line for line in lines))

    def test_chatbot_phrases_are_flagged(self):
        text = (
            "I hope this helps.\n"
            "Let me know if you need more.\n"
            "Of course! Here it is.\n"
            "Certainly!\n"
            "Found the smoking gun!\n"
        )
        code, lines = self.lint_stdin(text)
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 5)
        self.assertTrue(all("rule 20" in line for line in lines))

    def test_of_course_without_exclamation_passes(self):
        code, lines = self.lint_stdin("Of course the cache is stale.\n")
        self.assertEqual((code, lines), (0, []))

    def test_fenced_code_blocks_are_skipped(self):
        text = (
            "Before.\n"
            "```text\n"
            "delve — “quoted”\n"
            "```\n"
            "~~~\n"
            "pivotal\n"
            "~~~\n"
            "After.\n"
        )
        code, lines = self.lint_stdin(text)
        self.assertEqual((code, lines), (0, []))

    def test_text_after_a_fence_closes_is_checked(self):
        text = "```\ncode\n```\nThis is pivotal.\n"
        code, lines = self.lint_stdin(text)
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].startswith("<stdin>:4:"), lines[0])

    def test_a_longer_fence_is_not_closed_by_a_shorter_one(self):
        text = "````\n```\npivotal\n```\n````\npivotal\n"
        code, lines = self.lint_stdin(text)
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("<stdin>:6:"), lines[0])

    def test_inline_code_is_skipped_and_columns_stay_aligned(self):
        code, lines = self.lint_stdin("Run `delve — x` then delve.\n")
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("<stdin>:1:22: rule 7:"), lines[0])

    def test_double_backtick_inline_code_is_skipped(self):
        code, lines = self.lint_stdin("Use ``a ` pivotal`` here.\n")
        self.assertEqual((code, lines), (0, []))

    def test_files_are_reported_by_path_and_findings_sorted_by_position(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = os.path.join(tmp, "a.md")
            second = os.path.join(tmp, "b.md")
            with open(first, "w", encoding="utf-8") as handle:
                handle.write("Fine.\nA vibrant — day.\n")
            with open(second, "w", encoding="utf-8") as handle:
                handle.write("Clean.\n")
            result = run_lint(first, second)
        lines = result.stdout.decode("utf-8").splitlines()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            lines,
            [
                f"{first}:2:3: rule 7: AI vocabulary \"vibrant\". Use a plain word.",
                f"{first}:2:11: rule 13: em dash as a dash. End the sentence or use a comma.",
            ],
        )

    def test_clean_files_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ok.md")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("Plain text.\n")
            result = run_lint(path)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")

    def test_missing_file_exits_two_with_stderr_diagnostic(self):
        result = run_lint("/nonexistent/deslop-test.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"cannot read /nonexistent/deslop-test.md", result.stderr)

    def test_unreadable_file_does_not_hide_findings_in_the_others(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bad.md")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("pivotal\n")
            result = run_lint("/nonexistent/deslop-test.md", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"rule 7", result.stdout)

    def test_invalid_utf8_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bin.md")
            with open(path, "wb") as handle:
                handle.write(b"\xff\xfe\x00")
            result = run_lint(path)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"cannot read", result.stderr)


if __name__ == "__main__":
    unittest.main()
