---
name: graph-investigation
description: Use when an SRE investigation would benefit from a chart. Plot time series from Honeycomb, Elasticsearch, Sentry, or PagerDuty results, compare latencies across environments, show error-rate spikes, or draw any other chart that makes the investigation clearer. Writes a matplotlib PNG under the local chart directory from sre-config. The clippy incident investigation playbook attaches that PNG to the Notion page.
disable-model-invocation: true
---

# /graph-investigation

Generate a matplotlib PNG from data already in your conversation context (usually Honeycomb, Elasticsearch, Sentry, or PagerDuty query results). The local file is the fallback copy. The [**clippy**](../clippy/SKILL.md) incident investigation playbook attaches the PNG to the Notion investigation page. The chart directory comes from [**sre-config**](../sre-config/SKILL.md).

## Inputs

- **Data**: arrays you already have in context. Do NOT re-query unless the user asks.
- **Investigation**: the local chart directory from [**sre-config**](../sre-config/SKILL.md). Use `charts.root` when it is set. When it is empty, use `$SRE_ROOT` if that variable is set, otherwise `~/sre`. Create `<root>/investigations/<YYYY-MM-DD>-<slug>/` before plotting. The investigation record is the Notion page.
- **Filename**: a descriptive bare name for the chart.

## How to invoke

Build a JSON spec and pipe it to the `plot.py` script that ships alongside this skill (resolve [`./plot.py`](./plot.py) against this skill's directory). The script uses `uv run --with matplotlib` via a shebang. No venv setup.

This example uses synthetic latency readings and a fictional SLO for the Acme kite catalog.

```bash
cat <<'JSON' | <skill-dir>/plot.py
{
  "type": "line",
  "title": "Acme kite catalog p95 latency (synthetic)",
  "xlabel": "time (UTC)",
  "ylabel": "p95 latency (ms)",
  "investigation": "~/sre/investigations/2099-01-01-demo-kite-catalog",
  "filename": "demo-kite-catalog-p95",
  "x_is_time": true,
  "series": [
    {"name": "demo A", "x": ["2099-01-01T00:00:00Z", "2099-01-01T00:10:00Z"], "y": [20, 80]},
    {"name": "demo B", "x": ["2099-01-01T00:00:00Z", "2099-01-01T00:10:00Z"], "y": [10, 30]}
  ],
  "hlines": [{"y": 50, "label": "Demo SLO", "color": "red"}]
}
JSON
```

Stdout is a markdown embed relative to the chart directory (for example `![title](graphs/demo-kite-catalog-p95.png)`). Stderr is the absolute PNG path. Upload that absolute path, as [Attaching the chart](#attaching-the-chart) describes.

## Spec schema

| Field | Required | Notes |
|---|---|---|
| `type` | yes | `line`, `bar`, or `scatter` |
| `title` | yes | Chart title, also used as alt text |
| `xlabel` / `ylabel` | yes | Axis labels |
| `investigation` | yes* | Local chart directory. *May come from the `SRE_INVESTIGATION` env var instead |
| `filename` | yes | Bare name, no extension or slashes |
| `x_is_time` | no | `true` parses x values as ISO timestamps (line/scatter only) |
| `series` | yes | List of `{name, x[], y[], color?}` |
| `hlines` | no | `[{y, label?, color?}]` for thresholds / SLO lines |
| `annotations` | no | `[{x, y, text}]` for callouts |
| `xscale` / `yscale` | no | `linear` (default), `log`, or `symlog`. `log` requires strictly positive values; `symlog` handles zero/negative via a linear region near origin |
| `log_base` | no | Log base for log/symlog axes. Default `10` |
| `xlinthresh` / `ylinthresh` | no | Linear-region threshold for `symlog`. Default `1` |

**When to reach for log scale:**
- Y-axis spans multiple orders of magnitude (e.g. 1ms ↔ 10s latencies, 10 ↔ 1M request counts)
- Comparing exponential decay/growth (error rates collapsing post-fix, retry backoff)
- Long-tail percentile distributions where p50 and p99 differ by 100×

Stick to `linear` when the absolute delta matters more than the ratio (e.g. budget burn, headroom-to-SLO).

`log` will fail loudly on zero or negative y values. Use `symlog` if your series can dip to or below zero. `xscale: log` is incompatible with `x_is_time: true` (timestamps need a linear time axis).

## Output location

PNGs go to `<investigation>/graphs/<filename>.png`. The script refuses to run if that directory does not exist. Create the chart directory from [**sre-config**](../sre-config/SKILL.md) before plotting. Do not create a journal file. Stderr prints the absolute PNG path. Use that path when uploading.

## Attaching the chart

The [**clippy**](../clippy/SKILL.md) incident investigation playbook decides where the chart goes. Upload the PNG to the Notion investigation page when file upload is available. When it is not, upload the PNG to Google Drive and link it from the page. Keep the local PNG. When neither upload is available, report the local path.

Place the chart by intent:

- Metrics or latency charts go under Evidence or Timeline.
- A comparison of environment, version, or region goes under Root Cause.
- A before and after a fix goes under Validation.

Add a new chart below existing ones.

## Rules

- Use data already gathered in context. If data is missing, run the relevant query. Don't fabricate values.
- Keep filenames descriptive. `latency` is bad; `api-p95-after-hpa-bump` is good.
- One chart per concept. If you need prod + staging + canary, use three series on one chart, not three charts.
- If a chart turns out wrong, overwrite it by re-running with the same `filename`. Don't leave orphans.
- Never commit these PNGs to a git repo.

## Common mistakes

| Mistake | Fix |
|---|---|
| Relative `graphs/` path used as the Notion embed | That path resolves only next to the local file. Upload the PNG, or link the Drive file, and keep the local PNG |
| Passing timestamps as numbers | Set `x_is_time: true` and use ISO strings |
| Mixing units on one chart | Split into separate charts, or use `twinx`, which is not supported yet |
| Huge filename with spaces | Use hyphens, lowercase |
