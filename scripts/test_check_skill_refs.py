#!/usr/bin/env python3
"""Test the skill reference checker's command-line interface."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name("check_skill_refs.py")


class CheckSkillRefsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write("alpha/SKILL.md", "# Alpha\n")
        self.write("beta/SKILL.md", "# Beta\n")

    def write(self, path, content):
        target = self.root / ".agents" / "skills" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def run_checker(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *args],
                              cwd=self.temp.name, capture_output=True, text=True, check=False)

    def assert_diagnostics(self, result, expected):
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr.splitlines(), expected)

    def test_missing_link_and_inline_path(self):
        self.write("alpha/SKILL.md", "[Missing](missing.md#part)\n`../beta/gone.md`\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR001 path 'missing.md' does not exist",
            ".agents/skills/alpha/SKILL.md:2: SR001 path '../beta/gone.md' does not exist",
        ])

    def test_paths_outside_skills(self):
        (self.root / "README.md").write_text("# Root\n", encoding="utf-8")
        self.write("alpha/SKILL.md", "[Root](../../../README.md)\n`../../../README.md`\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR002 path '../../../README.md' resolves outside .agents/skills",
            ".agents/skills/alpha/SKILL.md:2: SR002 path '../../../README.md' resolves outside .agents/skills",
        ])

    def test_missing_outside_path_reports_both_rules(self):
        self.write("alpha/SKILL.md", "[Missing](../../../missing.md)\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR001 path '../../../missing.md' does not exist",
            ".agents/skills/alpha/SKILL.md:1: SR002 path '../../../missing.md' resolves outside .agents/skills",
        ])

    def test_symlink_outside_skills_is_rejected(self):
        outside = self.root / "README.md"
        outside.write_text("# Root\n", encoding="utf-8")
        (self.root / ".agents/skills/alpha/outside.md").symlink_to(outside)
        self.write("alpha/SKILL.md", "[Outside](outside.md)\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR002 path 'outside.md' resolves outside .agents/skills",
        ])

    def test_each_mention_form_needs_a_path(self):
        for mention in ("**beta**", "`beta`", "beta skill"):
            with self.subTest(mention=mention):
                self.write("alpha/SKILL.md", f"Read {mention}.\nRead {mention} again.\n")
                self.assert_diagnostics(self.run_checker(), [
                    ".agents/skills/alpha/SKILL.md:1: SR003 sibling skill 'beta' needs a relative path in this file",
                ])

    def test_one_path_covers_later_and_earlier_mentions(self):
        self.write("alpha/SKILL.md", "**beta**\nRead [**beta**](../beta/SKILL.md#part).\n`beta`\n")
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_nested_file_resolves_from_its_own_directory(self):
        self.write("alpha/references/guide.md", "Read **beta** (`../../beta/SKILL.md`).\n")
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_reach_is_per_file(self):
        self.write("alpha/SKILL.md", "Read [**beta**](../beta/SKILL.md).\n")
        self.write("alpha/references/guide.md", "Read **beta**.\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/references/guide.md:1: SR003 sibling skill 'beta' needs a relative path in this file",
        ])

    def test_placeholder_and_supporting_file_do_not_reach_skill_instructions(self):
        self.write("beta/references/guide.md", "# Guide\n")
        self.write("alpha/SKILL.md", "**beta**\n`../beta/<name>.md`\n[Guide](../beta/references/guide.md)\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR003 sibling skill 'beta' needs a relative path in this file",
        ])

    def test_forbidden_phrases(self):
        self.write("alpha/SKILL.md", "Use the Skill tool.\nRead through the harness.\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR004 replace forbidden phrase 'Skill tool' with 'read and follow'",
            ".agents/skills/alpha/SKILL.md:2: SR004 replace forbidden phrase 'through the harness' with 'read and follow'",
        ])

    def test_placeholders_urls_and_anchors_are_skipped(self):
        self.write("alpha/SKILL.md", "\n".join([
            "[Angle](../<name>/SKILL.md)", "[Braces](../{name}/SKILL.md)",
            "[Variable](../$name/SKILL.md)", "[Glob](../*/SKILL.md)",
            "`../<name>/SKILL.md`", "`../{name}/SKILL.md`", "`../$name/SKILL.md`",
            "`../*/SKILL.md`", "[Web](https://example.com/missing)",
            "[Mail](mailto:person@example.com)", "[Other](custom:missing)",
            "[Network](//example.com/missing)", "[Anchor](#section)",
        ]))
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_anchor_placeholders_do_not_hide_missing_paths(self):
        self.write("alpha/SKILL.md", "[Missing](missing.md#<section>)\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR001 path 'missing.md' does not exist",
        ])

    def test_frontmatter_and_fenced_code_are_skipped(self):
        self.write("alpha/SKILL.md", "\n".join([
            "---", "description: '**beta** Skill tool [missing](gone.md)'", "---",
            "```markdown", "**beta** through the harness [missing](gone.md)", "```",
            "~~~~", "`../gone.md`", "~~~", "Skill tool", "~~~~",
            "   ```", "**beta**", "   ```", "[Missing](missing.md)",
        ]))
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:15: SR001 path 'missing.md' does not exist",
        ])

    def test_self_mentions_and_unknown_names_are_exempt(self):
        self.write("alpha/references/guide.md", "**alpha** `alpha` alpha skill\n**unknown** `unknown` unknown skill\n")
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_diagnostics_sort_by_file_line_and_code(self):
        self.write("beta/SKILL.md", "[Z](z.md)\n[A](a.md)\n")
        self.write("alpha/SKILL.md", "Skill tool\n[Z](z.md) [A](a.md)\n")
        self.assert_diagnostics(self.run_checker(), [
            ".agents/skills/alpha/SKILL.md:1: SR004 replace forbidden phrase 'Skill tool' with 'read and follow'",
            ".agents/skills/alpha/SKILL.md:2: SR001 path 'a.md' does not exist",
            ".agents/skills/alpha/SKILL.md:2: SR001 path 'z.md' does not exist",
            ".agents/skills/beta/SKILL.md:1: SR001 path 'z.md' does not exist",
            ".agents/skills/beta/SKILL.md:2: SR001 path 'a.md' does not exist",
        ])

    def test_clean_tree(self):
        self.write("alpha/SKILL.md", "Read and follow [**beta**](../beta/SKILL.md).\n")
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_link_formats_and_inline_examples(self):
        self.write("alpha/notes(v1).md", "# Notes\n")
        self.write("alpha/space name.md", "# Space\n")
        self.write("alpha/SKILL.md", "\n".join([
            '[Notes](notes(v1).md "Notes")', "[Space](<space name.md>)",
            '[**beta**][sibling]', "[sibling]: ../beta/SKILL.md#part",
            '`![example](missing.png)`',
        ]))
        result = self.run_checker()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_default_root_comes_from_script_location(self):
        copied = self.root / "scripts" / SCRIPT.name
        copied.parent.mkdir()
        copied.write_bytes(SCRIPT.read_bytes())
        self.write("alpha/SKILL.md", "**beta**\n")
        result = subprocess.run([sys.executable, str(copied)], cwd=self.root.parent,
                                capture_output=True, text=True, check=False)
        self.assert_diagnostics(result, [
            ".agents/skills/alpha/SKILL.md:1: SR003 sibling skill 'beta' needs a relative path in this file",
        ])

    def test_usage_errors_exit_two(self):
        for args in (("--unknown",), ("--root",), ("--root", str(self.root / "missing"))):
            with self.subTest(args=args):
                result = self.run_checker(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
