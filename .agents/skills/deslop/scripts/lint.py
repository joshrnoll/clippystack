#!/usr/bin/env python3
"""Flag the deslop rules that a script can detect.

Usage: lint.py [FILE ...]

Reads each FILE, or standard input when no FILE is given. Prints one line per
finding as "path:line:col: rule N: message". Line and column are 1-based, and
the column counts characters. Standard input is reported as "<stdin>".

Checked rules, numbered as in SKILL.md:
  7   AI vocabulary: the listed words, whole-word, case-insensitive
  13  em dash (U+2014) and en dash (U+2013) used as a dash. An en dash between
      two digits is a numeric range and passes.
  19  curly quotes (U+2018, U+2019, U+201C, U+201D)
  20  the listed chatbot phrases

Fenced code blocks and single-line inline code spans are skipped. The other
rules need judgment, so a clean run does not mean the text is deslopped.

Exit codes:
  0  no findings
  1  findings
  2  a file could not be read (takes priority over 1)

Tests: python3 -m unittest discover -s <this directory>
"""
import argparse
import re
import sys

AI_WORDS = [
    "additionally", "crucial", "delve", "enduring", "enhance", "fostering",
    "garner", "interplay", "intricate", "landscape", "pivotal", "showcase",
    "tapestry", "testament", "underscore", "vibrant",
]
ABSTRACT_ONLY = {"landscape", "tapestry"}

WORD_RE = re.compile(
    r"(?<!\w)(" + "|".join(AI_WORDS) + r")(?!\w)", re.IGNORECASE
)
DASH_RE = re.compile("[—–]")
CURLY_RE = re.compile("[‘’“”]")
PHRASE_RE = re.compile(
    r"i hope this helps|let me know if|of course!|certainly!"
    r"|found the smoking gun",
    re.IGNORECASE,
)

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")


def mask_inline_code(line):
    """Blank out inline code spans, keeping every other column in place."""
    return CODE_SPAN_RE.sub(lambda m: " " * len(m.group(0)), line)


def prose_lines(text):
    """Yield (line number, line) for lines outside fenced code blocks."""
    fence = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE_RE.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
                continue
            yield number, line
        elif (
            match
            and match.group(1)[0] == fence[0]
            and len(match.group(1)) >= len(fence)
            and not match.group(2).strip()
        ):
            fence = None


def check_line(line):
    """Return (column, rule, message) for each finding in one line."""
    findings = []
    for m in WORD_RE.finditer(line):
        word = m.group(1).lower()
        note = " (flag only the abstract sense)" if word in ABSTRACT_ONLY else ""
        findings.append(
            (m.start() + 1, 7, f"AI vocabulary \"{m.group(1)}\"{note}. Use a plain word.")
        )
    for m in DASH_RE.finditer(line):
        start = m.start()
        if m.group(0) == "–":
            before = line[start - 1] if start else ""
            after = line[start + 1] if start + 1 < len(line) else ""
            if before.isdigit() and after.isdigit():
                continue
        name = "em dash" if m.group(0) == "—" else "en dash"
        findings.append(
            (start + 1, 13, f"{name} as a dash. End the sentence or use a comma.")
        )
    for m in CURLY_RE.finditer(line):
        findings.append(
            (m.start() + 1, 19, f"curly quote U+{ord(m.group(0)):04X}. Use a straight quote.")
        )
    for m in PHRASE_RE.finditer(line):
        findings.append(
            (m.start() + 1, 20, f"chatbot phrase \"{m.group(0)}\". Remove it.")
        )
    return findings


def lint_text(text):
    """Return sorted (line, column, rule, message) findings for text."""
    findings = []
    for number, line in prose_lines(text):
        for column, rule, message in check_line(mask_inline_code(line)):
            findings.append((number, column, rule, message))
    return sorted(findings)


def read_source(path):
    if path is None:
        return sys.stdin.buffer.read().decode("utf-8")
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Flag deslop rules 7, 13, 19, and 20 in text. "
        "Reads standard input when no FILE is given.",
    )
    parser.add_argument("files", nargs="*", metavar="FILE")
    args = parser.parse_args(argv)

    sources = args.files or [None]
    found = False
    failed = False
    for path in sources:
        label = "<stdin>" if path is None else path
        try:
            text = read_source(path)
        except (OSError, UnicodeDecodeError) as error:
            print(f"lint.py: cannot read {label}: {error}", file=sys.stderr)
            failed = True
            continue
        for line, column, rule, message in lint_text(text):
            print(f"{label}:{line}:{column}: rule {rule}: {message}")
            found = True
    if failed:
        return 2
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
