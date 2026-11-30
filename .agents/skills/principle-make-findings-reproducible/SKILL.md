---
name: principle-make-findings-reproducible
description: "Apply when a consequential finding rests on a query, command, measurement, or reproduction."
disable-model-invocation: true
metadata:
  principle-group: "Evidence and operations"
  principle-when: "Reporting a consequential finding from a query, command, measurement, or reproduction."
  principle-rule: "Leave enough evidence to rerun the check."
---

# Make Findings Reproducible

Record the evidence behind a consequential finding where the finding lives, as you go. Include enough to repeat the check: the tool, target (project, environment, or commit), exact query or command, time range or inputs, and the result that supports the conclusion. A file link or other direct source is enough for a simple claim that needs no query or measurement.

Keep ruled-out hypotheses with the evidence that ruled them out. Before calling a bug fixed or an incident resolved, verify that the symptom cleared and that the evidence supports the cause, not just a plausible explanation.

The sign that you skipped this is a root cause, measurement, or "fixed" claim that the next person cannot check.
