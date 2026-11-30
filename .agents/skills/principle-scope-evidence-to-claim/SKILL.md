---
name: principle-scope-evidence-to-claim
description: "Apply when evidence from one population, environment, or time period might be mistaken for a broader result."
disable-model-invocation: true
metadata:
  principle-group: "Evidence and operations"
  principle-when: "Using results from a population, environment, or time period to support a conclusion."
  principle-rule: "Keep the claim within what was checked."
---

# Scope Evidence to the Claim

Make the claim no broader than the evidence. Before reporting an error rate, anomaly, regression, or absence of impact, identify the population, environment, and time period actually checked. Separate traffic or records that do not belong to the claimed population, and show their effect when they explain the apparent signal.

Use exclusions supplied by the request or a documented source; never guess which traffic is internal or irrelevant. If you cannot separate the populations, state the narrower observation and the uncertainty. A staging result is not a production result, and one cluster is not a fleet-wide result.

The sign that you skipped this is a broad conclusion driven by a different workload or a narrower query.
