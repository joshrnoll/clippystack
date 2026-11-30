#!/usr/bin/env python3
"""Assemble a page from the shared template for one delivery target.

Usage: build_page.py <content.html> [output.html] --target local|inline|artifact [--title TITLE]

<content.html> holds body-level HTML: page CSS in a <style> block, markup, and
inline scripts. It must not contain <!doctype>, <html>, <head>, or <body>. The
script places it at the template's CONTENT marker and builds one target:

  local     a standalone document with the light/dark toggle, to open in a browser
  inline    a standalone document that takes its colors and fonts from the host
            theme variables, for a harness tool that renders HTML in the conversation
  artifact  a body fragment for the claude-artifact skill to publish

The first line of every output is <!-- html-page-target: TARGET -->. Without an
output path, the page goes to <temp dir>/<slug>-<YYYYmmdd-HHMMSS>.html, where the
slug comes from --title or the content file name. The script refuses to write
inside a git work tree and prints only the absolute output path.

--standalone is a deprecated alias for --target local. With neither option the
target is artifact, as before --target existed.
"""
import argparse
import datetime
import html
import pathlib
import re
import sys
import tempfile

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / "templates" / "page-body.html"
MARKER = "<!-- CONTENT -->"
TARGETS = ("local", "inline", "artifact")
REGION = re.compile(r"<!-- only:([a-z,]+) -->\n?(.*?)<!-- /only -->\n?", re.DOTALL)
FORBIDDEN = re.compile(r"<(!doctype|html|head|body)\b", re.IGNORECASE)


def fail(message):
    print(f"build_page.py: {message}", file=sys.stderr)
    sys.exit(2)


def select_regions(template, target):
    """Keep each only: region listed for target and drop the rest."""

    def keep(match):
        targets = match.group(1).split(",")
        unknown = set(targets) - set(TARGETS)
        if unknown:
            fail(f"template region names unknown targets: {', '.join(sorted(unknown))}")
        return match.group(2) if target in targets else ""

    page = REGION.sub(keep, template)
    if "<!-- only:" in page or "<!-- /only -->" in page:
        fail("template has an unclosed or nested only: region")
    return page


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60].strip("-") or "page"


def git_work_tree(path):
    """Return the first ancestor of path that holds a .git entry, or None."""
    for parent in path.parents:
        if (parent / ".git").exists():
            return parent
    return None


def document(title, body):
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{html.escape(title)}</title>\n</head>\n<body>\n{body}\n</body>\n</html>\n"
    )


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("content", help="body-level HTML file")
    parser.add_argument("output", nargs="?", help="output file (default: a new file in the temp dir)")
    parser.add_argument("--target", choices=TARGETS, help="delivery target (default: artifact)")
    parser.add_argument("--title", default="", help="page title, also used for the default file name")
    parser.add_argument("--standalone", action="store_true", help="deprecated alias for --target local")
    args = parser.parse_args()

    target = args.target
    if args.standalone:
        print("build_page.py: --standalone is deprecated; use --target local", file=sys.stderr)
        if target not in (None, "local"):
            fail(f"--standalone conflicts with --target {target}")
        target = "local"
    if target is None:
        target = "artifact"

    content_path = pathlib.Path(args.content)
    try:
        content = content_path.read_text()
    except OSError as error:
        print(f"build_page.py: cannot read content file: {error}", file=sys.stderr)
        sys.exit(1)
    match = FORBIDDEN.search(content)
    if match:
        fail(
            f"{args.content} contains {match.group(0)!r}; the content file holds body-level "
            "HTML only, and build_page.py adds the document shell"
        )

    if args.output:
        out = pathlib.Path(args.output).expanduser().resolve()
    else:
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        name = slugify(args.title or content_path.stem)
        out = pathlib.Path(tempfile.gettempdir()).resolve() / f"{name}-{stamp}.html"
    repo = git_work_tree(out)
    if repo:
        fail(
            f"refusing to write {out}: it is inside the git work tree {repo}; "
            "omit the output path to write to the temp dir"
        )

    template = TEMPLATE.read_text()
    page = select_regions(template, target)
    if page.count(MARKER) != 1:
        fail(f"template must contain exactly one {MARKER}")
    page = page.replace(MARKER, content)
    if target in ("local", "inline"):
        page = document(args.title, page)
    page = f"<!-- html-page-target: {target} -->\n{page}"

    try:
        out.write_text(page)
    except OSError as error:
        print(f"build_page.py: cannot write output: {error}", file=sys.stderr)
        sys.exit(1)
    print(out)


if __name__ == "__main__":
    main()
