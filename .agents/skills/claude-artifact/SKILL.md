---
name: claude-artifact
description: Publish an HTML or Markdown page as a real claude.ai Artifact (a private, org-scoped, shareable web page at claude.ai/artifact/<id>) by shelling out to the Claude Code CLI. Use when the user asks to create, make, publish, or share an artifact; wants a claude.ai artifact URL; or wants to share a rendered page through Claude.
disable-model-invocation: true
---

# Claude Artifact

Publish a rendered page as a genuine **claude.ai Artifact** using the built-in
`Artifact` tool inside the `claude` (Claude Code) CLI. The result is a
`https://claude.ai/artifact/<id>` URL that is private to the author's org
by default and shareable from the page header.

## When to use

Use this skill when the user asks to:

- create, make, publish, or share an artifact
- get a **claude.ai** artifact URL for a page/report/dashboard
- share a rendered HTML/Markdown page through Claude

## Why shelling out is required

The `Artifact` tool only exists inside the `claude` CLI binary, gated behind
`isEnabled(){return wtt()}`. Agents in other harnesses, such as Codex or Cursor,
don't have it. So this skill invokes `claude` as a subprocess and lets *it* call
the tool. If you are already running in Claude Code and the `Artifact` tool is
available to you, call it directly instead of running the script.

## Prerequisites (check these first if it fails)

The `Artifact` tool only loads when **all** of these hold (from `wtt()` in the
binary):

1. **`claude` CLI installed** and on PATH.
2. **First-party auth** — logged in with a claude.ai *subscription* account
   (`/login` → "Claude account with subscription"), **not** an API key /
   Bedrock / Vertex. Check: `security find-generic-password -s "Claude Code-credentials" -w`
   should show `"subscriptionType"` (e.g. `team`, `max`).
3. **Recent enough version.** The `tengu_cobalt_plinth` GrowthBook flag rollout
   has been **version-gated**. `2.1.181` did NOT have it; **`2.1.193`+ works**.
   If the tool is missing, upgrade first:
   ```bash
   brew upgrade claude-code   # Homebrew-managed installs
   claude --version           # confirm >= 2.1.193
   ```
   You can inspect the flag value (freshly re-fetched after any `claude` run):
   ```bash
   python3 -c "import json,os; s=json.dumps(json.load(open(os.path.expanduser('~/.claude.json'))).get('cachedGrowthBookFeatures')); i=s.find('tengu_cobalt_plinth\"'); print(s[i-2:i+30])"
   ```
4. **Headless override.** In non-interactive `-p`/print mode the tool is
   SDK-default-off, so `CLAUDE_CODE_ARTIFACT=1` must be set. (In a normal
   interactive `claude` session it's on automatically.) The helper script sets
   this for you.

If the tool still won't load after upgrading and confirming subscription auth,
it's a GrowthBook rollout targeting issue for that account — not something this
skill can force on. Report that plainly instead of faking a URL.

## Page format

Build every artifact page with the **html-page** skill (`../html-page/SKILL.md` from this file). It owns the shared template, the styling rules, and `build_page.py`. Build the page with `--target artifact`, which makes a body fragment. The Artifact tool supplies the document shell and takes the title from the publish command's `title` argument. Artifacts block external assets under a strict CSP, which the html-page rules already respect.

## What I will do

1. Build the page with the **html-page** skill and `--target artifact`.
2. Publish it and capture the URL:
   ```bash
   scripts/publish_artifact.sh <file> <favicon-emoji> [title] [existing-url]
   ```
3. Report the `https://claude.ai/artifact/<id>` URL, noting it's private
   to the user's org by default (they must be logged into claude.ai to view it,
   and choose when to share).
4. If publishing fails, tell the user why. When **html-page** sent you here, it
   falls back to a local page.

## Command

From this skill directory:

```bash
# New artifact
scripts/publish_artifact.sh /tmp/report.html "📊"

# With an explicit title
scripts/publish_artifact.sh /tmp/report.html "📊" "Q3 Latency Report"

# Redeploy / update an existing artifact (same URL, new version)
scripts/publish_artifact.sh /tmp/report.html "📊" "Q3 Latency Report" "https://claude.ai/artifact/<id>"
```

The script prints only the artifact URL on success, or `NO_ARTIFACT_TOOL` if the
tool wasn't available (see Prerequisites).

## Notes / gotchas

- **Favicon is required** by the tool — one or two emoji only (e.g. `"📊"`,
  `"⚡🔥"`). Keep it stable across redeploys of the same artifact; change it only
  on a hard topic pivot.
- **Updating vs. new:** re-publishing the *same file path* in the same session
  redeploys to the same URL. From a fresh session (which the CLI subprocess
  always is), pass the existing `url` argument to target an existing artifact;
  otherwise a new URL is minted every time.
- **Privacy:** artifacts are private to the author and org, cannot be made
  public, and require claude.ai login to view.
