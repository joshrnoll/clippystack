# Honeycomb telemetry

## What this source contains

Honeycomb records events and traces that show how a service behaved around a change. Boards, SLOs, triggers, markers, and saved queries may show which behavior the team watched or investigated. Telemetry can establish a runtime condition and its timing; it does not by itself establish why someone changed the code.

## How to search it

Use the available read-only Honeycomb connector, API, or UI. Inspect its tools before querying. Some connectors expose `get_workspace_context`, `get_environment`, `get_dataset`, `run_query`, and `get_query_results`; use the names and result identifiers the current connector actually provides.

1. **Find the right environment and dataset.** Resolve the service from the code anchor. Discover available environments and datasets, then inspect the dataset's actual columns. Do not assume fields such as `error` or `service.name` exist. Keep production, staging, and internal traffic separate.
2. **Query a bounded period.** Start around the change, deploy, or incident date. Count relevant events and break them down by the available service, endpoint, error, or status fields. Compare the same population before and after the change; use rates with a denominator when traffic volume changed. Use the returned query-run identifier to fetch results when the connector separates execution from retrieval.
3. **Inspect representative traces.** Follow trace or request identifiers for examples that match the code path. Check the span sequence, duration, error fields, and retry behavior. A trace can show a failure mechanism, but not an author's intent.
4. **Check the team's recorded context.** Search relevant boards, SLOs, triggers, deploy markers, and saved query history when available. A written description or linked incident may explain the decision. A chart or threshold alone is only supporting evidence.

## What to return

- Environment, dataset, service, and time window
- Exact query specification, filters, breakdowns, and result link or identifier
- Counts or rates with their denominator, plus one or two representative trace links when useful
- Relevant SLO, trigger, marker, board, or saved-query text with author and date if available
- The connection to the target code, labeled as direct evidence or inference
- Retention, missing fields, unavailable environments, and other coverage gaps

Keep queries narrow and read-only. Do not save a query, create a marker, change an SLO or trigger, or export raw telemetry. A spike near a commit is correlation; look for a PR, incident, or written decision before claiming causation.
