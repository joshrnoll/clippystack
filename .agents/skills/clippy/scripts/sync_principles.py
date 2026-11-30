#!/usr/bin/env python3
"""Generate clippy's principle index and the leaves' OpenAI configuration.

See README.md beside this script for the frontmatter subset and exit codes.
"""

import argparse
from dataclasses import dataclass
import difflib
import json
from pathlib import Path
import re
import sys


GROUPS = ["Design", "Evidence and operations", "Delegation"]
START = "<!-- principles:start -->"
END = "<!-- principles:end -->"
KEY = r"[A-Za-z][A-Za-z0-9_-]*"
FIELD = re.compile(rf"({KEY}):(?: (.*))?")
CITATION = re.compile(r"\*\*(principle-[^*\n]+)\*\*")


class Invalid(Exception):
    """The repository contains invalid or stale content. Exit with code 1."""


class OperationalError(Exception):
    """An input cannot be read or the index markers are invalid. Exit with code 2."""


def diagnostic(path, line, message):
    return f"{path}:{line}: {message}"


def read_text(path, *, optional=False):
    try:
        with path.open(encoding="utf-8", newline="") as stream:
            return stream.read()
    except FileNotFoundError:
        if optional:
            return ""
        raise OperationalError(diagnostic(path, 1, "file does not exist")) from None
    except (OSError, UnicodeError) as error:
        raise OperationalError(diagnostic(path, 1, str(error))) from None


def scalar(raw, path, line):
    """Read a plain scalar or a double-quoted string with JSON escapes."""
    raw = raw.strip()
    if raw.startswith('"'):
        try:
            value = json.loads(raw)
            value.encode("utf-8")
        except (ValueError, UnicodeError):
            raise Invalid(diagnostic(path, line, "unsupported double-quoted scalar")) from None
        if isinstance(value, str):
            return value
    elif raw and not (
        raw[0] in "'[]{}&*!|>@`%#,"
        or re.match(r"[-?:](?:\s|$)", raw)
        or re.search(r":(?:\s|$)|\s#", raw)
    ):
        if raw in ("true", "false"):
            return raw == "true"
        return raw
    raise Invalid(diagnostic(path, line, "unsupported scalar syntax"))


def frontmatter(text, path):
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise Invalid(diagnostic(path, 1, "expected opening frontmatter ---"))
    fields, metadata = {}, {}
    in_metadata = False
    for number, line in enumerate(lines[1:], 2):
        if line == "---":
            return fields, metadata, lines[number:], number
        if not line.strip():
            continue
        nested = line.startswith("  ") and not line.startswith("   ")
        match = FIELD.fullmatch(line[2:] if nested else line)
        if not match or (nested and not in_metadata):
            raise Invalid(diagnostic(path, number, "unsupported frontmatter syntax"))
        key, raw = match.groups()
        target = metadata if nested else fields
        if key in target:
            raise Invalid(diagnostic(path, number, f"duplicate key {key}"))
        if not nested:
            in_metadata = key == "metadata"
        if not nested and key == "metadata":
            if raw is not None and raw.strip():
                raise Invalid(diagnostic(path, number, "metadata must be an indented map"))
            fields[key] = (metadata, number)
        else:
            target[key] = (scalar(raw or "", path, number), number)
    raise Invalid(diagnostic(path, len(lines) + 1, "expected closing frontmatter ---"))


@dataclass
class Principle:
    path: Path
    title: str
    group: str
    when: str
    rule: str

    @property
    def name(self):
        return self.path.parent.name


def read_principle(path):
    fields, metadata, body, end_line = frontmatter(read_text(path), path)

    def required(mapping, key):
        if key not in mapping:
            raise Invalid(diagnostic(path, end_line, f"missing {key}"))
        return mapping[key]

    name, line = required(fields, "name")
    if not isinstance(name, str) or name != path.parent.name or not name.startswith("principle-"):
        raise Invalid(diagnostic(path, line, "name must match its directory and start with principle-"))
    description, line = required(fields, "description")
    if not isinstance(description, str) or not description.strip():
        raise Invalid(diagnostic(path, line, "description must be a nonempty string"))
    disabled, line = required(fields, "disable-model-invocation")
    if disabled is not True:
        raise Invalid(diagnostic(path, line, "disable-model-invocation must be true"))
    group, line = required(metadata, "principle-group")
    if group not in GROUPS:
        raise Invalid(diagnostic(path, line, f"unknown principle-group {group!r}; GROUPS = {GROUPS!r}"))
    sentences = []
    for key in ("principle-when", "principle-rule"):
        value, line = required(metadata, key)
        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value.splitlines()) != 1
            or value != value.strip()
            or not value.endswith(".")
        ):
            raise Invalid(diagnostic(path, line, f"{key} must be single-line text ending with a period"))
        sentences.append(value)
    for offset, line in enumerate(body, end_line + 1):
        if line.strip():
            match = re.fullmatch(r"# (\S.*?)\s*", line)
            if match:
                title = re.sub(r"\s+#+$", "", match[1])
                return Principle(path, title, group, *sentences)
            raise Invalid(diagnostic(path, offset, "body must start with an H1 title"))
    raise Invalid(diagnostic(path, end_line + 1, "missing H1 title"))


def prose_lines(text):
    """Yield line numbers and text outside backtick or tilde fences."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        content = re.sub(r"^(?:\s*>[ \t]?)+", "", line)
        content = re.sub(r"^\s*(?:[-+*]|\d+[.)])\s+", "", content)
        match = re.match(r"^\s*(`{3,}|~{3,})(.*)$", content)
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = None
        elif match and (match[1][0] != "`" or "`" not in match[2]):
            fence = match[1]
        else:
            yield number, line


def validate_citations(skills, names):
    for path in sorted(skills.rglob("*.md")):
        for number, line in prose_lines(read_text(path)):
            for match in CITATION.finditer(line):
                name = match[1]
                if "<" not in name and ">" not in name and name not in names:
                    raise Invalid(diagnostic(path, number, f"unresolved principle citation **{name}**"))


def marker_bounds(text, path):
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == START]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise OperationalError(diagnostic(path, 1, f"expected one ordered pair of {START} and {END} markers"))
    return lines, starts[0], ends[0]


def generate_index(text, path, principles):
    lines, start, end = marker_bounds(text, path)
    by_name = {leaf.name: leaf for leaf in principles}
    by_title = {leaf.title: leaf.name for leaf in principles}
    order = []
    for line in lines[start + 1:end]:
        linked = re.match(r"^- \[\*\*.*?\*\*\]\(\.\./(principle-[^/]+)/SKILL\.md\)\.", line)
        legacy = re.match(r"^- \*\*(.+)\.\*\*", line)
        if linked:
            name = linked[1]
        elif legacy:
            name = by_title.get(legacy[1])
        else:
            continue
        if name in by_name and name not in order:
            order.append(name)
    order.extend(leaf.name for leaf in principles if leaf.name not in order)
    ordered = [by_name[name] for name in order]
    groups = []
    for group in GROUPS:
        entries = [
            f"- [**{leaf.title}**](../{leaf.name}/SKILL.md). {leaf.when} {leaf.rule}"
            for leaf in ordered
            if leaf.group == group
        ]
        if entries:
            groups.append(f"**{group}**\n\n" + "\n".join(entries))
    block = "\n" + "\n\n".join(groups) + "\n\n"
    return "".join(lines[:start + 1]) + block + "".join(lines[end:])


def openai_config(title):
    return (
        f"interface:\n  display_name: {json.dumps(title, ensure_ascii=False)}\n"
        "policy:\n  allow_implicit_invocation: false\n"
    )


def sync(root, check):
    skills = root / ".agents/skills"
    if not skills.is_dir():
        raise OperationalError(diagnostic(skills, 1, "skills directory does not exist"))
    paths = [directory / "SKILL.md" for directory in sorted(skills.glob("principle-*")) if directory.is_dir()]
    principles = [read_principle(path) for path in paths]
    validate_citations(skills, {leaf.name for leaf in principles})
    index = skills / "clippy/SKILL.md"
    old_index = read_text(index)
    generated = [(index, old_index, generate_index(old_index, index, principles))]
    for leaf in principles:
        path = leaf.path.parent / "agents/openai.yaml"
        generated.append((path, read_text(path, optional=True), openai_config(leaf.title)))
    changed = [(path, old, new) for path, old, new in generated if old != new]
    if check:
        for path, old, new in changed:
            old_lines, new_lines = old.splitlines(keepends=True), new.splitlines(keepends=True)
            matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines)
            first = next(code for code in matcher.get_opcodes() if code[0] != "equal")
            print(diagnostic(path, first[1] + 1, "generated content is stale; run .agents/skills/clippy/scripts/sync_principles.py"), file=sys.stderr)
            diff = difflib.unified_diff(old_lines, new_lines, fromfile=str(path), tofile=f"{path} (generated)")
            for line in diff:
                sys.stderr.write(line)
                if not line.endswith("\n"):
                    sys.stderr.write("\n\\ No newline at end of file\n")
        return 1 if changed else 0
    for path, _, new in changed:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="") as stream:
                stream.write(new)
        except (OSError, UnicodeError) as error:
            raise OperationalError(diagnostic(path, 1, str(error))) from None
        print(path)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report stale files without writing")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4], help="repository root")
    args = parser.parse_args()
    try:
        return sync(args.root.resolve(), args.check)
    except Invalid as error:
        print(error, file=sys.stderr)
        return 1
    except (OperationalError, OSError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
