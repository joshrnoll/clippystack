---
name: sre-config
description: "Keys, meanings, and empty-key wording for SRE scope. Use when the daily SRE briefing, an incident investigation, or a chart needs GitHub orgs, Linear teams, Slack channels, test workloads, PagerDuty services, Elasticsearch environments, Notion investigation identifiers, or the chart directory. Defines the lookup order. Stores no org, channel, team, workload, instance, or Notion identifier."
disable-model-invocation: true
---

# SRE config

This skill lists the keys, what each key means, and what to say when a key is empty. It stores no org names, channels, teams, workload names, Elasticsearch or Kibana instance names, or Notion identifiers.

[references/example.md](references/example.md) shows the key shape with empty placeholders. That file is not config. Do not read values from it, and do not fill it in inside this repository. Do not recover config from this repository or its history.

Lookup is per key. The first hit wins. An empty string or an empty list is a hit, so a later step does not fill it. A key that is absent is a miss. A missing file is a miss, not an error.

## Lookup

1. The request itself, when it states the key.
2. The harness's instructions or memory, as a block whose first line is `sre-config`. The following lines are YAML in the shape of [references/example.md](references/example.md).
3. The file at `$SRE_CONFIG` when that variable is set, otherwise `~/.config/skills/sre-config.md`.
4. A Notion page, only when an earlier step set `notion.config_page` and a Notion connection exists. Read that page for keys that are still missing. When no Notion connection exists, write `Notion: not available`, say the config page was not read, and continue with the keys already found. That line is not a failure.

Step 2 is custom instructions or memory on a bot, and the instruction text the harness has already loaded on a local agent. Step 3 is a file on that same machine. A file on another computer is not visible. Prefer step 2 when the machine has no home-directory copy.

After lookup, apply the empty-key sentence for that key. Say it once. When the sentence says to ask, ask once, in one question that names every empty required key. Do not guess a value. Do not scan that dimension. Do not say the scan was clean. `github.orgs`, `linear.teams`, `pagerduty.services`, `test_workloads`, `notion.config_page`, and `charts.root` keep the empty behavior in their own sentences. Do not invent a value for them.

## Keys

`github.orgs`. Orgs whose pull requests count. Empty means the GitHub scan is limited to the authenticated user, and the briefing says the org filter is not configured.

`linear.teams`. Teams whose issues count. Empty means issues assigned to the authenticated user only, and the briefing says the team filter is not configured.

`slack.alert_channels`. Channels to read for firing or flapping alerts. Required for that scan. Empty means `slack.alert_channels: not configured`. Ask once which channels to read. Do not read alert channels.

`slack.customer_channels`. Channels where customers report impact. Required before the loudest signal can be `none`. Empty means `slack.customer_channels: not configured`. Ask once which channels those are. Do not read them, and do not say `none`.

`slack.incident_channels`. Channels that hold an active incident. Required for that scan. Empty means `slack.incident_channels: not configured`. Ask once which channels to read. Do not read incident channels, and do not say there is no active incident.

`test_workloads`. Identifiers to exclude from customer-impact counts. Empty means no exclusion. Never invent one. An empty list is not `not configured`.

`pagerduty.services`. Optional filter. Empty means incidents visible to the authenticated user, and the briefing says the service filter is not configured. Still query PagerDuty when the harness can reach it.

`elasticsearch.environments`. A list of `role` and `name`. `role` is `production` or `staging`, or another role the user adds. `name` is the user's label for that instance. This skill does not interpret the label. The harness matches the label to the connection it has. An empty list means Elasticsearch is not configured. Ask once which environments to query, and do not pick an instance the connection happens to offer. A `role` that is absent from the list means that role is not configured. Do not query it. An entry whose `name` is empty means that role's name is not configured. Ask once for the label, and do not query it. Keep each role's results separate.

`notion.investigations`. `url`, `database_id`, and `data_source_id`. The briefing and the investigation use the three values to open the database. The property names are the contract in [../clippy/references/sre-root.md](../clippy/references/sre-root.md). The user's database has to use those names. The database title is not required. When any of the three is empty, the investigations database is not configured. Name the empty key and ask once. The incident investigation stops before it creates or edits a page and does not write a local file. The briefing marks Investigations `not configured` and still gathers every other configured source.

`notion.config_page`. Optional pointer used only in lookup step 4. Empty means skip step 4.

`charts.root`. Optional directory for chart files. Empty means `$SRE_ROOT` when that variable is set, otherwise `~/sre`. Charts are scratch files. The investigation record stays the Notion page. Write each PNG at `<root>/investigations/<YYYY-MM-DD>-<slug>/graphs/<name>.png`.
