# Investigation: <title>

**Date:** <YYYY-MM-DD>
**Environment:** <environment>
**Severity:** <severity>

> Sections below are scaffolding. Keep what's relevant, delete what isn't.
> Minimum useful investigation = Summary + Timeline + Next Steps. The rest grows
> in as the investigation matures into a writeup.
> Status, Last touched, Resolved, tags, and cross-references are properties on
> the database page. Keep the Date, Environment, and Severity lines above matched
> to those properties.

## Summary
<2–3 sentences: what's happening, who reported it, blast radius, current status.>

## Impact
<Who/what is affected. User-visible symptoms. Confirmed repro + workaround if any.>

## Timeline
| Time (UTC) | Event |
| --- | --- |
| `YYYY-MM-DD HH:MM` |  |

## Root Cause
<Confirmed cause once known: the mechanism, with code/PR links. Until then, keep
the working hypothesis here and revise it as evidence lands.>

**Prior art:** <Link related investigation pages and set Related investigations to those pages. Related from is the synced backlink.>

**Open questions:**
1.

### Hypothesis ruled out / parked
<Dead ends, explicitly. What you considered and why you dropped it. As valuable
as the answer. Stops the next person re-walking it.>

### Evidence
<Raw evidence: Sentry issues, PagerDuty incidents, dashboards, log and metric findings, sample IDs. Paste
the literal numbers so the trail is reproducible.>

## Mitigation Applied
| Setting | Before | After |
| --- | --- | --- |
|  |  |  |

## Validation
<How you confirmed the mitigation worked. Steady-state measurements and post-fix
metrics. Note whether it's a true fix or a temporary mitigation.>

## Monitoring
<Alerting/observability gaps this exposed. What should have caught it earlier.>

## Follow-up Items
### Short-term
- [ ]

### Long-term
- [ ]

## Saved Queries
<The queries you actually ran, copy-pasteable, with service, dataset or project, and time
range. Copy the name, service, project, exact query, and time range into the Saved queries property.
The service is `sentry`, `honeycomb`, `elasticsearch`, or `pagerduty`.>

## Related
<Notion page links to related investigations, with Related investigations set to those same pages. Also URLs for retros and Linear epics.>

## Resolution
<Set when closing the investigation: root cause, the fix (PR/commit links), how it was verified,
confirmation the signal cleared, and the customer-facing impact window.>

## Executive Summary
<Written when closing, for a non-SRE audience. Plain language.>

### Customer impact
### Root cause
### Timeline
| Time (UTC) | Event |
| --- | --- |
|  |  |

### Mitigations applied
| Step | Effect | Who |
| --- | --- | --- |
|  |  |  |

### Detection gap
<Could this have been caught earlier? What alert/signal was missing?>

### What's still open
1.
