# Source playbooks

The why skill chooses sources based on the question. For a broad investigation with substantial independent searches, it can assign sources to subagents in parallel. The playbooks are concrete examples for common services. Adapt them to the available connector, API, or CLI. Search Honeycomb and Elasticsearch separately when both are in scope and accessible.

| Category | Playbook | Example service it documents |
|---|---|---|
| Source control history | [`code-archaeology.md`](./sources/code-archaeology.md) | git, `gh` |
| Issue / ticket tracker | [`linear.md`](./sources/linear.md) | Linear (adapt for Jira, GitHub Issues, Plane, Shortcut) |
| Long-form documents | [`notion.md`](./sources/notion.md) | Notion (adapt for Confluence, Google Docs, Coda) |
| Real-time team chat | [`slack.md`](./sources/slack.md) | Slack (adapt for Discord, Microsoft Teams, Mattermost) |
| Infrastructure observability | [`honeycomb.md`](./sources/honeycomb.md) | Honeycomb traces, events, SLOs, and query history |
| Infrastructure observability | [`elastic.md`](./sources/elastic.md) | Elasticsearch logs and indexed events |
| Error / exception tracking | [`sentry.md`](./sources/sentry.md) | Sentry (adapt for Rollbar, Bugsnag, Airbrake) |

Cross-cutting:

- [`incident-postmortem.md`](./sources/incident-postmortem.md). Add this if the target code looks defensive (null checks, retry, timeout, rate limit, feature flag, egress guard, OOM handler).
