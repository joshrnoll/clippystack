#!/usr/bin/env bash
# Publish an HTML/Markdown file as a claude.ai Artifact via the Claude Code CLI.
#
# Usage:
#   publish_artifact.sh <file.html|.md> <favicon-emoji> [title] [existing-url]
#
# Prints only the resulting claude.ai artifact URL on success, or
# "NO_ARTIFACT_TOOL" if the Artifact tool is not available in this claude build
# (see SKILL.md "Prerequisites" — usually a version < 2.1.193 or non-subscription auth).
set -euo pipefail

FILE="${1:?usage: publish_artifact.sh <file> <favicon-emoji> [title] [existing-url]}"
FAVICON="${2:?favicon emoji required (one or two emoji, e.g. \"📊\")}"
TITLE="${3:-}"
URL="${4:-}"

if ! command -v claude >/dev/null 2>&1; then
  echo "error: 'claude' CLI not found on PATH" >&2
  exit 1
fi

if [ ! -f "$FILE" ]; then
  echo "error: file not found: $FILE" >&2
  exit 1
fi

# Absolute path so the subprocess (which runs in a fresh cwd) resolves it.
ABS="$(cd "$(dirname "$FILE")" && pwd)/$(basename "$FILE")"

# Build a tightly-scoped instruction. The Artifact tool reads the file itself,
# wraps it in the doctype/head/body skeleton, and deploys it.
PROMPT="Publish the file ${ABS} as a Claude artifact using the Artifact tool. \
Use favicon \"${FAVICON}\". \
Do NOT modify the file's contents in any way."
[ -n "$TITLE" ] && PROMPT="${PROMPT} Use the title \"${TITLE}\"."
[ -n "$URL" ] && PROMPT="${PROMPT} Redeploy to the existing artifact at ${URL} (pass it as the url argument)."
PROMPT="${PROMPT} After publishing, output ONLY the resulting claude.ai artifact URL on a single line, with no other text. \
If the Artifact tool is not available to you, output exactly: NO_ARTIFACT_TOOL"

# CLAUDE_CODE_ARTIFACT=1 is required in headless (-p) mode; harmless otherwise.
OUT="$(CLAUDE_CODE_ARTIFACT=1 claude -p "$PROMPT" \
  --allowedTools Artifact Read \
  --dangerously-skip-permissions 2>&1)"

# Extract the artifact URL if present; otherwise pass through the raw output so
# the caller can see NO_ARTIFACT_TOOL or an error.
ARTIFACT_URL="$(printf '%s\n' "$OUT" | grep -oE 'https://claude\.ai/(code/)?artifact/[A-Za-z0-9_-]+' | head -n1 || true)"

if [ -n "$ARTIFACT_URL" ]; then
  echo "$ARTIFACT_URL"
elif printf '%s' "$OUT" | grep -q 'NO_ARTIFACT_TOOL'; then
  echo "NO_ARTIFACT_TOOL"
  exit 2
else
  echo "$OUT" >&2
  echo "error: no artifact URL returned (see output above)" >&2
  exit 3
fi
