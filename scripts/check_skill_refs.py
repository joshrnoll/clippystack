#!/usr/bin/env python3
"""Check relative paths and sibling skill references in Markdown files."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
LINK_START = re.compile(r"\[[^\]\n]*\]\(\s*")
REFERENCE_START = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
PLACEHOLDER = re.compile(r"[<>{}$*]")
FORBIDDEN = re.compile(r"Skill tool|through the harness", re.IGNORECASE)


@dataclass(order=True, frozen=True)
class Diagnostic:
    path: str
    line: int
    code: str
    message: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.code} {self.message}"


def prose_lines(content):
    """Keep source line numbers while skipping frontmatter and fenced code."""
    lines = content.splitlines()
    frontmatter = bool(lines and lines[0].strip() == "---")
    fence = None
    for number, line in enumerate(lines, 1):
        if frontmatter:
            if number > 1 and line.strip() in {"---", "..."}:
                frontmatter = False
            continue
        match = FENCE.match(line)
        if fence:
            if (match and match[1][0] == fence[0]
                    and len(match[1]) >= len(fence) and not match[2].strip()):
                fence = None
            continue
        if match:
            fence = match[1]
            continue
        yield number, line


def destination(text):
    """Read a Markdown destination, including balanced parentheses."""
    if text.startswith("<"):
        end = text.find(">")
        return text[1:end] if end >= 0 else ""
    depth = 0
    end = 0
    while end < len(text):
        char = text[end]
        if char == "\\" and end + 1 < len(text):
            end += 2
            continue
        if char.isspace() or (char == ")" and depth == 0):
            break
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        end += 1
    return re.sub(r"\\([\\ ()])", r"\1", text[:end])


def relative_paths(line):
    """Yield link destinations and inline-code paths that start with ../."""
    code = list(INLINE_CODE.finditer(line))
    for match in code:
        value = match[2].strip()
        if value.startswith("../"):
            yield value
    # Code examples can contain link syntax without making a Markdown link.
    plain = list(line)
    for match in code:
        plain[match.start():match.end()] = " " * (match.end() - match.start())
    plain = "".join(plain)
    starts = list(LINK_START.finditer(plain))
    reference = REFERENCE_START.match(plain)
    if reference:
        starts.append(reference)
    for match in starts:
        target = destination(plain[match.end():])
        if target and not target.startswith(("/", "#")) and not SCHEME.match(target):
            yield target


def check_file(path, root, skills_root, names, mention_pattern):
    display_path = path.relative_to(root).as_posix()
    owner = path.relative_to(skills_root).parts[0]
    mentions = {}
    reached = set()
    diagnostics = set()
    for number, line in prose_lines(path.read_text(encoding="utf-8")):
        for match in FORBIDDEN.finditer(line):
            diagnostics.add(Diagnostic(display_path, number, "SR004",
                                       f"replace forbidden phrase '{match[0]}' with 'read and follow'"))
        for match in mention_pattern.finditer(line):
            name = next(group for group in match.groups() if group is not None)
            if name != owner:
                mentions.setdefault(name, number)
        for target in relative_paths(line):
            target = target.split("#", 1)[0]
            if not target or PLACEHOLDER.search(target):
                continue
            resolved = (path.parent / target).resolve()
            try:
                relative = resolved.relative_to(skills_root)
            except ValueError:
                diagnostics.add(Diagnostic(display_path, number, "SR002",
                                           f"path '{target}' resolves outside .agents/skills"))
                relative = None
            if not resolved.exists():
                diagnostics.add(Diagnostic(display_path, number, "SR001",
                                           f"path '{target}' does not exist"))
            elif (relative and len(relative.parts) == 2 and relative.parts[0] in names
                  and relative.parts[1] == "SKILL.md"):
                reached.add(relative.parts[0])
    for name, number in mentions.items():
        if name not in reached:
            diagnostics.add(Diagnostic(display_path, number, "SR003",
                                       f"sibling skill '{name}' needs a relative path in this file"))
    return diagnostics


def check(root):
    skills_root = (root / ".agents" / "skills").resolve()
    if not skills_root.is_dir():
        raise ValueError(f"skill directory not found: {skills_root}")
    names = {path.name for path in skills_root.iterdir() if path.is_dir()}
    if not names:
        return []
    alternatives = "|".join(re.escape(name) for name in sorted(names))
    mention_pattern = re.compile(
        rf"\*\*({alternatives})\*\*|(?<!`)`({alternatives})`(?!`)"
        rf"|(?<![\w-])({alternatives}) skill\b"
    )
    diagnostics = set()
    for path in sorted(skills_root.rglob("*.md")):
        diagnostics.update(check_file(path, root, skills_root, names, mention_pattern))
    return sorted(diagnostics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        metavar="REPO", help="repository root, defaults to this script's repository")
    args = parser.parse_args()
    try:
        diagnostics = check(args.root.resolve())
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: error: {error}\n")
    for diagnostic in diagnostics:
        print(diagnostic, file=sys.stderr)
    return 1 if diagnostics else 0


if __name__ == "__main__":
    sys.exit(main())
