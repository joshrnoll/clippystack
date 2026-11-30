#!/usr/bin/env python3
"""Test principle generation through its command-line interface."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("sync_principles.py").resolve()


class SyncPrinciplesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.skills = self.root / ".agents/skills"
        self.index = self.skills / "clippy/SKILL.md"
        self.index.parent.mkdir(parents=True)
        self.index.write_text(
            "# Clippy\n\nKeep this intro.\n\n<!-- principles:start -->\n\n"
            "<!-- principles:end -->\n\n## After\n\nKeep this ending.\n",
            encoding="utf-8",
        )
        self.leaf = self.add_leaf("principle-example", "Example")

    def add_leaf(self, name, title, group="Design"):
        path = self.skills / name / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nname: {name}\ndescription: An example principle.\n"
            "disable-model-invocation: true\nmetadata:\n"
            f"  principle-group: {json.dumps(group)}\n"
            '  principle-when: "Choosing an interface."\n'
            '  principle-rule: "Keep it small."\n'
            f"---\n\n# {title}\n\nKeep this body.\n",
            encoding="utf-8",
        )
        return path

    def run_cli(self, *args, code=0, script=SCRIPT):
        result = subprocess.run(
            [sys.executable, str(script), "--root", str(self.root), *args],
            capture_output=True, text=True, cwd=self.root,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result

    def replace(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def snapshot(self):
        return {path.relative_to(self.root): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}

    def test_regenerate_is_idempotent(self):
        original_leaf = self.leaf.read_bytes()
        result = self.run_cli()
        config = self.leaf.parent / "agents/openai.yaml"
        self.assertEqual(result.stdout.splitlines(), [str(self.index), str(config)])
        self.assertEqual(self.leaf.read_bytes(), original_leaf)
        self.assertEqual(
            self.index.read_text(encoding="utf-8"),
            "# Clippy\n\nKeep this intro.\n\n<!-- principles:start -->\n\n"
            "**Design**\n\n"
            "- [**Example**](../principle-example/SKILL.md). Choosing an interface. Keep it small.\n\n"
            "<!-- principles:end -->\n\n## After\n\nKeep this ending.\n",
        )
        before = self.snapshot()
        self.assertEqual(self.run_cli().stdout, "")
        self.assertEqual(self.run_cli("--check").stderr, "")
        self.assertEqual(self.snapshot(), before)

    def test_check_catches_drift_without_writing(self):
        self.run_cli()
        self.replace(self.index, "Keep it small.", "Make it large.")
        before = self.snapshot()
        result = self.run_cli("--check", code=1)
        self.assertIn(f"{self.index}:9: generated content is stale", result.stderr)
        self.assertIn(f"--- {self.index}\n+++ {self.index} (generated)\n@@", result.stderr)
        self.assertIn("- [**Example**]", result.stderr)
        self.assertIn("Make it large.", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.snapshot(), before)

    def assert_invalid_leaf(self, old, new, message, line):
        self.run_cli()
        # Stale outputs must remain untouched when validation fails.
        self.replace(self.index, "Keep it small.", "Stale output.")
        self.replace(self.leaf, old, new)
        before = self.snapshot()
        for args in [(), ("--check",)]:
            result = self.run_cli(*args, code=1)
            self.assertIn(f"{self.leaf}:{line}:", result.stderr)
            self.assertIn(message, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertEqual(self.snapshot(), before)

    def test_bad_group(self):
        self.assert_invalid_leaf('principle-group: "Design"', 'principle-group: "Unknown"', "GROUPS = ['Design', 'Evidence and operations', 'Delegation']", 6)

    def test_name_must_match_directory(self):
        self.assert_invalid_leaf("name: principle-example", "name: principle-other", "name must match its directory", 2)

    def test_missing_metadata_key(self):
        self.assert_invalid_leaf('  principle-rule: "Keep it small."\n', "", "missing principle-rule", 8)

    def test_unresolved_citation(self):
        path = self.skills / "clippy/playbooks/example.md"
        path.parent.mkdir()
        path.write_text("# Example\n\nApply **principle-x**.\n", encoding="utf-8")
        before = self.snapshot()
        for args in [(), ("--check",)]:
            result = self.run_cli(*args, code=1)
            self.assertIn(f"{path}:3: unresolved principle citation **principle-x**", result.stderr)
            self.assertEqual(self.snapshot(), before)

    def test_fenced_citations_and_placeholders_are_skipped(self):
        path = self.skills / "clippy/reference.md"
        path.write_text(
            "**principle-example** and **principle-<title>**.\n"
            "```md\n**principle-absent**\n```\n"
            "   ~~~~markdown\n**principle-also-absent**\n   ~~~~~\n"
            "````\n```\n**principle-still-fenced**\n````\n"
            "> ```md\n> **principle-quoted**\n> ```\n"
            "- ```md\n  **principle-listed**\n  ```\n",
            encoding="utf-8",
        )
        self.run_cli()
        self.run_cli("--check")
        number = len(path.read_text(encoding="utf-8").splitlines()) + 1
        with path.open("a", encoding="utf-8") as stream:
            stream.write("**principle-outside**\n")
        result = self.run_cli("--check", code=1)
        self.assertIn(f"{path}:{number}: unresolved principle citation **principle-outside**", result.stderr)

    def test_order_preservation_and_append(self):
        self.add_leaf("principle-zebra", "Zebra")
        self.add_leaf("principle-evidence", "Evidence", "Evidence and operations")
        self.add_leaf("principle-delegation", "Delegation", "Delegation")
        self.run_cli()
        first = "- [**Example**](../principle-example/SKILL.md). Choosing an interface. Keep it small."
        second = "- [**Zebra**](../principle-zebra/SKILL.md). Choosing an interface. Keep it small."
        self.replace(self.index, first + "\n" + second, second + "\n" + first)
        self.add_leaf("principle-alpha", "Alpha")
        self.run_cli()
        text = self.index.read_text(encoding="utf-8")
        entries = [line.split("**")[1] for line in text.splitlines() if line.startswith("- [")]
        self.assertEqual(entries, ["Zebra", "Example", "Alpha", "Evidence", "Delegation"])
        self.assertLess(text.index("**Design**"), text.index("**Evidence and operations**"))
        self.assertLess(text.index("**Evidence and operations**"), text.index("**Delegation**"))
        self.run_cli("--check")

    def test_openai_yaml_regeneration_uses_h1(self):
        self.run_cli()
        config = self.leaf.parent / "agents/openai.yaml"
        self.assertEqual(config.read_bytes(), b'interface:\n  display_name: "Example"\npolicy:\n  allow_implicit_invocation: false\n')
        self.replace(self.leaf, "# Example", '# Use "small" interfaces')
        config.write_text("unrelated: stale\n", encoding="utf-8")
        before = self.snapshot()
        result = self.run_cli("--check", code=1)
        self.assertIn(f"{config}:1:", result.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertIn(str(config), self.run_cli().stdout)
        self.assertEqual(config.read_bytes(), b'interface:\n  display_name: "Use \\"small\\" interfaces"\npolicy:\n  allow_implicit_invocation: false\n')
        self.assertIn('[**Use "small" interfaces**]', self.index.read_text(encoding="utf-8"))
        self.run_cli("--check")

    def test_legacy_entries_preserve_order(self):
        self.add_leaf("principle-zebra", "Zebra")
        self.replace(self.index, "<!-- principles:start -->\n\n", "<!-- principles:start -->\n\n**Design**\n\n- **Zebra.** Old when. Old rule.\n- **Example.** Old when. Old rule.\n\n")
        self.run_cli()
        text = self.index.read_text(encoding="utf-8")
        self.assertLess(text.index("[**Zebra**]"), text.index("[**Example**]"))

    def test_unsupported_frontmatter_reports_its_line(self):
        for value in ["'single quotes'", "[list]", "{map: value}", "|", ">", "&anchor text", "*alias", "!tag text", "plain # comment", "plain: mapping", '"bad\\q"', '"bad\\ud800"']:
            with self.subTest(value=value):
                self.add_leaf("principle-example", "Example")
                self.assert_invalid_leaf("description: An example principle.", f"description: {value}", "unsupported", 3)
                # Restore the valid fixture before the next regeneration.
                self.add_leaf("principle-example", "Example")

    def test_nested_maps_and_duplicate_keys_are_rejected(self):
        for replacement, message in [
            ("extra:\n  nested: value\n", "unsupported scalar syntax"),
            ("description: Duplicate.\n", "duplicate key description"),
            ("metadata:\n", "duplicate key metadata"),
            ("  principle-rule: Duplicate.\n", "duplicate key principle-rule"),
            ("   extra: Bad indentation.\n", "unsupported frontmatter syntax"),
        ]:
            with self.subTest(replacement=replacement):
                self.add_leaf("principle-example", "Example")
                self.assert_invalid_leaf('  principle-rule: "Keep it small."\n', '  principle-rule: "Keep it small."\n' + replacement, message, 9)
                self.add_leaf("principle-example", "Example")

    def test_required_boolean_h1_and_sentence_validation(self):
        for old, new, message, line in [
            ("disable-model-invocation: true", "disable-model-invocation: false", "must be true", 4),
            ("disable-model-invocation: true", 'disable-model-invocation: "true"', "must be true", 4),
            ("# Example", "## Example", "body must start with an H1", 11),
            ('principle-when: "Choosing an interface."', 'principle-when: "No period"', "single-line text ending with a period", 7),
            ('principle-rule: "Keep it small."', 'principle-rule: "Two\\nlines."', "single-line text ending with a period", 8),
        ]:
            with self.subTest(new=new):
                self.add_leaf("principle-example", "Example")
                self.assert_invalid_leaf(old, new, message, line)
                self.add_leaf("principle-example", "Example")

    def test_plain_metadata_and_quoted_name(self):
        self.replace(self.leaf, "name: principle-example", 'name: "principle-example"')
        self.replace(self.leaf, 'principle-when: "Choosing an interface."', "principle-when: Choosing an interface.")
        self.replace(self.leaf, 'principle-rule: "Keep it small."', "principle-rule: Keep it small.")
        self.run_cli()
        self.run_cli("--check")

    def test_missing_or_invalid_markers_are_operational_errors(self):
        original = self.index.read_text(encoding="utf-8")
        for text in [original.replace("<!-- principles:start -->", ""), original + "<!-- principles:end -->\n", original.replace("principles:start", "temporary").replace("principles:end", "principles:start").replace("temporary", "principles:end")]:
            with self.subTest(text=text):
                self.index.write_text(text, encoding="utf-8")
                before = self.snapshot()
                result = self.run_cli(code=2)
                self.assertIn(f"{self.index}:1: expected one ordered pair", result.stderr)
                self.assertEqual(self.snapshot(), before)

    def test_unreadable_output_prevents_all_writes(self):
        config = self.leaf.parent / "agents/openai.yaml"
        config.parent.mkdir()
        config.write_bytes(b"\xff")
        before = self.snapshot()
        result = self.run_cli(code=2)
        self.assertIn(f"{config}:1:", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_missing_skill_file_is_an_operational_error(self):
        self.leaf.unlink()
        before = self.snapshot()
        result = self.run_cli("--check", code=2)
        self.assertIn(f"{self.leaf}:1: file does not exist", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_diff_reports_missing_final_newline(self):
        self.run_cli()
        config = self.leaf.parent / "agents/openai.yaml"
        config.write_bytes(config.read_bytes().rstrip(b"\n"))
        before = self.snapshot()
        result = self.run_cli("--check", code=1)
        self.assertIn("\n\\ No newline at end of file\n", result.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_default_root_comes_from_script_location(self):
        script = self.skills / "clippy/scripts/sync_principles.py"
        script.parent.mkdir()
        shutil.copyfile(SCRIPT, script)
        result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, cwd=self.temp.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.index), result.stdout)
        self.run_cli("--check")


if __name__ == "__main__":
    unittest.main()
