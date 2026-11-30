# Incident & Postmortem Context

- **Linear**. Look for tickets with the team's incident, severity, or postmortem labels.
- **Slack**. Search the workspace's incident channels around the dates the target code was added.
- **Git**: commits with messages like "fix for incident", "add defensive check", "revert" followed by "re-apply with..." are strong signals
- **Honeycomb**: inspect traces, SLOs, triggers, and deploy or incident markers around the change; separate runtime evidence from any written rationale
- **Elasticsearch**: search bounded production and staging log windows for the guarded error, retry, or timeout pattern; record the exact query and environment
