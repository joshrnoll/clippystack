# SRE root

Investigations are pages in a Notion database. Read `notion.investigations.url`, `notion.investigations.database_id`, and `notion.investigations.data_source_id` from [**sre-config**](../../sre-config/SKILL.md). Do not record those values in this repository.

This file is the property-name schema. The user's database has to use these names. The database title is not required.

## Schema

The database has these properties. Write them by these names.

| Property | Type | Detail |
| --- | --- | --- |
| Title | title | Readable title made from the slug |
| Slug | text | Lowercase, with spaces converted to hyphens. Replaces the directory slug |
| Status | select | `active`, `paused`, or `resolved`. Replaces `status` |
| Severity | select | `low`, `medium`, `high`, or `critical`. Replaces `severity` |
| Environment | select | `production`, `staging`, `dev`, or `multi`. Replaces `environment` |
| Date | date | `YYYY-MM-DD`, local date. Replaces `created` |
| Last touched | date | `YYYY-MM-DD`, local date. Replaces `last_touched`. Set on every change |
| Resolved | date | `YYYY-MM-DD`, local date. Replaces `resolved`. Set only at closeout |
| Linked tickets | text | One ticket per line. Replaces `related_tickets` |
| Related incidents | text | One incident per line. Replaces `related_incidents` |
| Related PRs | text | One pull request per line. Replaces `related_prs` |
| Related Sentry | text | One Sentry issue per line. Replaces `related_sentry` |
| Saved queries | text | One entry per query. Replaces `saved_queries`. The Saved Queries section keeps the full query text as well |
| Tags | multi-select | New options are allowed. Replaces `tags` |
| Related investigations | relation | Self-relation to this database. Replaces a relative link to another investigation |
| Related from | relation | Two-way synced backlink of Related investigations |

One investigation is one page whose Date and Slug match. The same slug on another date is a different investigation.

Write Linked tickets, Related incidents, Related PRs, and Related Sentry as one reference per line.

Each Saved queries entry names the service, the project, the exact query, and the time range. The service is `sentry`, `honeycomb`, `elasticsearch`, or `pagerduty`. Copy those same facts into the Saved Queries section of the page so a person can rerun them.

Related investigations lists the pages this investigation points at. Related from lists the pages that point at this one. Setting Related investigations updates Related from. Leave Related from alone.

Fill Severity, Environment, Tags, and the text properties only from facts already in hand. Leave an unknown property empty.

## Page body

The page body is the markdown sections in [../assets/investigation-template.md](../assets/investigation-template.md). The Date, Environment, and Severity lines in that header match those properties.

Link another investigation with its Notion page URL in Prior art or Related, and set Related investigations to that page.

## Charts

`plot.py` in the [**graph-investigation**](../../graph-investigation/SKILL.md) skill writes a local PNG. That file is the fallback copy of the chart. The investigation record stays on the Notion page.

Read `charts.root` from [**sre-config**](../../sre-config/SKILL.md). When that key is empty, the root is `$SRE_ROOT` when that variable is set, and `~/sre` otherwise.

```text
<root>/investigations/<YYYY-MM-DD>-<slug>/graphs/<name>.png
```

Create that directory when a chart is needed. Do not add a journal file next to the PNG.

Upload the PNG to the investigation page when Notion can upload a file or an image. When it cannot, upload the PNG to Google Drive and put that link on the page. Keep the local PNG in either case. When neither upload is available, keep the local PNG and report its path.

## Notion operations

Name each operation by what it does. The same steps apply in Claude Code and in Codex.

- Search the database.
- Create a page with these properties and this body.
- Update the page properties.
- Append blocks to the page body.
- Upload a file or image to the page, when that capability exists.

When no Notion connection is available, the incident investigation writes `Notion: not available` and stops. Do not write the investigation to a local file. The briefing records the same line and continues. That line is not a failure.

## Sources

The briefing and the investigation name services: GitHub, Sentry, Honeycomb, Elasticsearch, Linear, Slack, PagerDuty, and Notion. The harness uses the connection it has for each service. When the harness cannot reach a service, report `<Service>: not available` and continue. That line is not a failure. The [**graph-investigation**](../../graph-investigation/SKILL.md) skill requires [`uv`](https://docs.astral.sh/uv/) on `PATH` to run `plot.py`.
