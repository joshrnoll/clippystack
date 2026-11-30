---
name: gogcli
description: "Use gogcli (`gog`) to read or modify Google Workspace data from the shell: Gmail, Calendar, Drive, Docs, Sheets, Slides, Contacts, Tasks, Chat, Forms, Meet, Apps Script, Admin, and related APIs. Trigger when the user asks to use gog/gogcli or asks for Google Workspace operations that are available through gog."
disable-model-invocation: true
triggers:
  - gogcli
  - gog
  - use gog
  - Google Workspace CLI
  - Gmail CLI
  - Drive CLI
  - Calendar CLI
---

# gogcli

Before using `gog`, check whether the current harness has a built-in Google Workspace integration. Prefer that integration for any operation it supports. Use `gogcli` as a fallback when the built-in integration is unavailable or cannot perform the requested operation. If the user explicitly asks to use `gogcli`, follow that request.

Use `gog` for Google Workspace operations from the terminal. It supports Gmail, Calendar, Chat, Classroom, Drive, Contacts, Tasks, Sheets, Docs, Slides, People, Forms, Meet, Apps Script, Analytics, Search Console, Ads, Groups, Admin, Keep, YouTube, Maps, and Photos.

Docs: https://gogcli.sh/

## Goal

Use `gog` safely and scriptably for Google Workspace tasks, preferring read-only discovery before mutation and JSON/plain output for parsing.

## Availability check

First determine how to invoke `gog`:

```bash
command -v gog || command -v /opt/homebrew/bin/gog
```

If present, inspect the current version and top-level help:

```bash
gog --version
gog --help
```

If `gog` is not available, suggest installing:

```bash
brew install gogcli
# or
brew install steipete/tap/gogcli
```

Docker fallback:

```bash
docker run --rm ghcr.io/openclaw/gogcli:latest version
```

## Authentication workflow

Before API calls, check account/auth state:

```bash
gog auth status
gog auth list --check
gog auth doctor --check --no-input
```

Initial setup:

```bash
gog auth credentials ~/Downloads/client_secret_*.json
gog auth add you@gmail.com --services gmail,calendar,drive,docs,sheets,contacts
gog auth alias set default you@gmail.com
```

Use one of these account selectors when needed:

```bash
export GOG_ACCOUNT=you@gmail.com
gog --account you@gmail.com gmail search 'newer_than:7d' --max 10
```

For one-off short-lived auth, `GOG_ACCESS_TOKEN` / `--access-token` can bypass stored refresh tokens.

## Agent-safe defaults

- Prefer `--json` for structured results and `--plain` for TSV/stable text.
- Use `--no-input` in automation so commands fail instead of prompting.
- Use `--dry-run` before mutations when supported.
- Use `--gmail-no-send` or `GOG_GMAIL_NO_SEND=1` unless the user explicitly wants an email sent.
- Ask for confirmation before destructive or externally visible actions: sending email, sharing/unsharing, deleting/trashing, editing docs/sheets/slides, changing permissions, admin changes, or bulk operations.
- For untrusted fetched text in JSON/raw output, use `--wrap-untrusted` when the output may be fed to an LLM or automation.
- For CI/agents, prefer explicit `--account`, `--client`, `--no-input`, `--json`, and exact command paths.

Useful global flags:

```bash
--account EMAIL          # select account
--client NAME            # select stored OAuth client/token bucket
--json                   # JSON output
--plain                  # stable TSV-like text
--results-only           # primary result only in JSON mode
--select field,path      # select JSON fields best-effort
--dry-run                # preview intended changes
--force                  # skip confirmations for destructive commands
--no-input               # never prompt
--enable-commands ...    # runtime command allow-list
--disable-commands ...   # runtime command deny-list
--gmail-no-send          # block Gmail send operations
```

## Discover commands and flags

Do not guess command syntax. Inspect help or machine-readable schema:

```bash
gog --help
gog <command> --help
gog <command> <subcommand> --help
gog schema --json > gog-schema.json
gog schema drive ls --json
gog agent exit-codes
```

Major command groups from `gog --help`:

- `auth` — credentials, accounts, aliases, service accounts, keyring, doctor.
- `gmail` — search/read/send/drafts/labels/settings/history/watch/raw.
- `calendar` — list/search/create/update/delete events, freebusy, conflicts, working location.
- `drive` — ls/search/tree/du/inventory/audit/download/upload/share/permissions/bulk/raw.
- `docs` — cat/write/edit/find-replace/format/tabs/export/raw.
- `sheets` — get/update/append/format/tables/charts/conditional-format/export/raw.
- `slides` — create/export/read/replace text/create from markdown/template.
- `contacts`, `people`, `tasks`, `chat`, `forms`, `meet`, `appscript`.
- `groups`, `admin` — Workspace groups, users, org units; admin typically requires domain-wide delegation.
- `backup` — encrypted account backups.
- `schema`, `agent`, `config`, `completion`, `version`.

Top-level aliases include `send` → `gmail send`, `ls` → `drive ls`, `search` → `drive search`, `download` → `drive download`, `upload` → `drive upload`, `login` → `auth add`, `status` → `auth status`, `me`/`whoami` → `people me`.

## Common read-only workflows

### Gmail search/read

```bash
gog gmail search 'newer_than:7d' --max 10 --json
gog gmail get <messageId> --sanitize-content --json
gog gmail thread get <threadId> --sanitize-content --json
```

### Calendar

```bash
gog calendar events --today --json
gog calendar search 'review' --json
gog calendar freebusy --from '2026-05-16T09:00:00-07:00' --to '2026-05-16T17:00:00-07:00' --json
gog calendar conflicts --json
```

### Drive discovery/audits

```bash
gog drive ls --max 20 --json
gog drive search 'name contains "report"' --json
gog drive tree --parent <folderId> --depth 2 --json
gog drive du --parent <folderId> --depth 2 --sort size --json
gog drive inventory --parent <folderId> --max 0 --depth 0 --json > drive-inventory.json
gog drive audit sharing --parent <folderId> --internal-domain example.com --json
```

### Docs, Sheets, Slides

```bash
gog docs cat <docId> --tab "Notes"
gog docs list-tabs <docId> --json
gog sheets get <spreadsheetId> 'Sheet1!A1:D20' --json
gog sheets metadata <spreadsheetId> --json
gog slides list-slides <presentationId> --json
gog slides read-slide <presentationId> <slideObjectId> --json
```

### Raw API dumps

Use raw commands when normal output omits needed fields:

```bash
gog drive raw <fileId> --fields 'id,name,mimeType,owners(emailAddress)' --json
gog docs raw <docId> --json > doc-api.json
gog gmail raw <messageId> --format metadata --json
gog sheets raw <spreadsheetId> --include-grid-data --json
gog contacts raw people/c123 --person-fields names,emailAddresses,phoneNumbers --json
```

## Mutating workflows

Ask before running these unless the user already explicitly authorized the action.

### Send or draft email

Prefer drafts first:

```bash
gog gmail drafts create --to user@example.com --subject "Subject" --body "Body" --json
```

Only send with explicit approval:

```bash
gog gmail send --to user@example.com --subject "Subject" --text "Body"
```

Safety guard while drafting/testing:

```bash
gog --gmail-no-send gmail send --to user@example.com --subject test --text body
GOG_GMAIL_NO_SEND=1 gog gmail send --to user@example.com --subject test --text body
```

### Calendar events

```bash
gog calendar create --summary "Review" \
  --from "2026-05-16T10:00:00-07:00" \
  --to   "2026-05-16T10:30:00-07:00" \
  --dry-run

gog calendar update <eventId> --summary "Updated title" --dry-run
gog calendar delete <eventId> --dry-run
```

### Drive files and permissions

```bash
gog drive upload ./file.pdf --parent <folderId> --dry-run
gog drive share <fileId> --email user@example.com --role reader --dry-run
gog drive bulk remove-public --parent <folderId> --dry-run
gog drive delete <fileId> --dry-run
```

### Docs editing

```bash
gog docs write <docId> --append --markdown --text '## Status'
gog docs write <docId> --replace --markdown --content-file README.md --dry-run
gog docs find-replace <docId> old new --dry-run
gog docs format <docId> --match Status --bold --font-size 18
```

### Sheets editing/formatting

```bash
gog sheets update <spreadsheetId> 'Sheet1!A1:B2' --values-json '[["a","b"],["c","d"]]' --dry-run
gog sheets append <spreadsheetId> 'Sheet1!A:B' --values-json '[["new","row"]]' --dry-run
gog sheets conditional-format list <spreadsheetId> --json
```

## Backups

Encrypted backup commands:

```bash
gog backup init --repo ~/Projects/backup-gog --remote <git-remote-url>
gog backup push --services all --account you@gmail.com
gog backup push --services gmail --account you@gmail.com --query 'newer_than:7d' --max 25
gog backup status
gog backup verify
gog backup export --out ~/Documents/gog-backup-export
```

Backups may include sensitive personal/work data. Confirm scope and destination before exporting or pushing.

## Gmail watches

For push notification workflows:

```bash
gog gmail watch start --topic projects/<project>/topics/<topic> --label INBOX
gog gmail watch status
gog gmail watch renew
gog gmail watch stop

gog gmail watch serve \
  --bind 127.0.0.1 --port 8788 --path /gmail-pubsub \
  --token <shared> \
  --hook-url http://127.0.0.1:18789/hooks/agent
```

State is stored under `~/.config/gogcli/state/gmail-watch/<account>.json` on many systems.

## Safety profiles / restricted binaries

The docs describe build-time safety profiles such as read-only or agent-safe binaries:

```bash
./build-safe.sh safety-profiles/agent-safe.yaml -o bin/gog-agent-safe
./build-safe.sh safety-profiles/readonly.yaml -o bin/gog-readonly
```

Use a safety-profile binary when available for high-risk automation. Runtime `--enable-commands` cannot override baked-in disabled commands.

## Troubleshooting

### `gog: command not found`

Homebrew may have installed it outside the current shell `PATH`:

```bash
/opt/homebrew/bin/gog --help
```

### Auth failures

```bash
gog auth doctor --check --no-input
gog auth list --check
gog auth services
```

Verify the service was authorized. Re-run `gog auth add <email> --services ...` if scopes are missing.

### Unsure about flags or JSON shape

```bash
gog <path> --help
gog schema <path> --json
gog <path> ... --json --results-only
gog <path> ... --json --select id,name,mimeType
```

### Need stable exit handling

```bash
gog agent exit-codes
```

## References

- Main docs: https://gogcli.sh/
- Install: https://gogcli.sh/install.html
- Quickstart: https://gogcli.sh/quickstart.html
- Command reference: https://gogcli.sh/commands/
- Safety profiles: https://gogcli.sh/safety-profiles.html
- Raw API dumps: https://gogcli.sh/raw-api.html
