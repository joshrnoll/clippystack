# Elasticsearch logs and indexed events

## What this source contains

Elasticsearch can hold application logs, error records, infrastructure events, and other indexed telemetry. Use it to check whether a condition handled by the target code occurred, when it occurred, and in which environment. Logs describe behavior; a human-written incident or PR is stronger evidence of the reason for a code change.

## How to search it

Use the available read-only Elasticsearch connector, API, or UI. Choose the production or staging cluster explicitly, and keep their results separate. Check the connector's tool schemas for supported query types.

1. **Find a narrow index pattern.** Start with the owning service and a known log or event index prefix. If index discovery is needed, filter it by that prefix. Inspect field names before assuming `@timestamp`, `message`, `log.level`, or a trace ID exists. Do not list every index.
2. **Search a bounded period.** Query around the relevant deploy, commit, or incident. Filter by environment and service, then by an exact error string, symbol, endpoint, or request identifier. Set a small result limit and return only fields needed to evaluate the question. For an index with `@timestamp`, an ES|QL search can take this shape:

   ```esql
   FROM logs-my-service-*
   | WHERE @timestamp >= NOW() - 1 hour
   | SORT @timestamp DESC
   | LIMIT 100
   ```

   Replace the index, time range, and field names with discovered values. Use a bounded Query DSL search when ES|QL cannot express the needed filter or the connector only supports Query DSL.
3. **Measure the pattern.** Count matching records by time and relevant error, version, or service fields. Compare the same environment and population before and after the change. Inspect a small set of representative records to verify that the aggregation matches the code path.
4. **Follow identifiers.** If records contain request, trace, incident, or deployment identifiers, use them to connect related events. Hand links to another source's investigator instead of treating a matching timestamp as a proven cause.

## What to return

- Cluster and environment, index pattern, time window, and exact query
- Fields inspected, total or bucketed counts, and representative document links or identifiers
- The specific error string or event pattern tied to the target code
- Any exclusions for internal or test traffic, plus retention or missing-index gaps
- A clear distinction between observed behavior and inferred motivation

Keep every search read-only and scoped. Do not persist raw logs or credentials. A production cluster can contain internal traffic, and a missing record can reflect retention, ingestion delay, or the wrong index rather than absence of the event.
