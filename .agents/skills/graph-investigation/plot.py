#!/usr/bin/env -S uv run --quiet --with matplotlib python3
"""Render a matplotlib chart from a JSON spec on stdin into an SRE investigation.

Reads a JSON spec (schema documented in SKILL.md) from stdin, writes a PNG to
<investigation>/graphs/<filename>.png, prints the markdown embed line (relative
to the chart directory) to stdout and the absolute path to stderr.

Invoked via a uv shebang so no venv setup is required:
    cat spec.json | ./plot.py
"""

import datetime as _dt
import json
import os
import sys


def _die(msg: str, code: int = 1) -> "None":
    print(f"plot.py: {msg}", file=sys.stderr)
    sys.exit(code)


def _parse_time(values):
    out = []
    for v in values:
        s = str(v).replace("Z", "+00:00")
        try:
            out.append(_dt.datetime.fromisoformat(s))
        except ValueError:
            _die(f"could not parse timestamp {v!r}; use ISO 8601 (e.g. 2099-01-01T00:00:00Z)")
    return out


def _apply_scale(ax, axis: str, scale: str, log_base, linthresh):
    if scale in (None, "linear"):
        return
    if scale not in ("log", "symlog"):
        _die(f"unsupported {axis}scale {scale!r}; use linear, log, or symlog")
    kwargs = {"base": log_base}
    if scale == "symlog":
        kwargs["linthresh"] = linthresh
    if axis == "x":
        ax.set_xscale(scale, **kwargs)
    else:
        ax.set_yscale(scale, **kwargs)


def main() -> None:
    raw = sys.stdin.read()
    if not raw.strip():
        _die("no JSON spec on stdin")
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as exc:
        _die(f"invalid JSON: {exc}")

    chart_type = spec.get("type")
    if chart_type not in ("line", "bar", "scatter"):
        _die("'type' must be one of: line, bar, scatter")

    for field in ("title", "xlabel", "ylabel", "filename", "series"):
        if field not in spec:
            _die(f"missing required field: {field!r}")

    series = spec["series"]
    if not isinstance(series, list) or not series:
        _die("'series' must be a non-empty list")

    x_is_time = bool(spec.get("x_is_time", False))
    xscale = spec.get("xscale", "linear")
    yscale = spec.get("yscale", "linear")
    log_base = spec.get("log_base", 10)
    xlinthresh = spec.get("xlinthresh", 1)
    ylinthresh = spec.get("ylinthresh", 1)

    if x_is_time and chart_type == "bar":
        _die("x_is_time is only supported for line/scatter charts")
    if x_is_time and xscale == "log":
        _die("xscale: log is incompatible with x_is_time: true (time axis must be linear)")

    # `log` requires strictly positive values; fail loudly per the documented
    # contract rather than letting matplotlib silently clip. Use symlog for data
    # that can dip to or below zero.
    if yscale == "log":
        for s in series:
            if any(v is not None and v <= 0 for v in s.get("y", [])):
                _die("yscale: log requires strictly positive y values; use symlog for zero/negative data")

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 5.5))

    for idx, s in enumerate(series):
        name = s.get("name", f"series {idx + 1}")
        ys = s.get("y")
        xs = s.get("x")
        if ys is None:
            _die(f"series {name!r} missing 'y'")
        color = s.get("color")
        if xs is None:
            xs = list(range(len(ys)))
        elif x_is_time:
            xs = _parse_time(xs)

        if chart_type == "line":
            ax.plot(xs, ys, label=name, color=color, marker="o", markersize=3)
        elif chart_type == "scatter":
            ax.scatter(xs, ys, label=name, color=color)
        else:  # bar
            # Offset grouped bars when multiple series share categorical x.
            width = 0.8 / len(series)
            base = list(range(len(ys)))
            positions = [b + idx * width for b in base]
            ax.bar(positions, ys, width=width, label=name, color=color)
            if idx == len(series) - 1:
                centers = [b + width * (len(series) - 1) / 2 for b in base]
                ax.set_xticks(centers)
                ax.set_xticklabels([str(x) for x in xs])

    for hl in spec.get("hlines", []):
        ax.axhline(
            y=hl["y"],
            color=hl.get("color", "red"),
            linestyle="--",
            linewidth=1.2,
            label=hl.get("label"),
        )

    for ann in spec.get("annotations", []):
        x = ann["x"]
        if x_is_time:
            x = _parse_time([x])[0]
        ax.annotate(
            ann.get("text", ""),
            xy=(x, ann["y"]),
            xytext=(8, 8),
            textcoords="offset points",
            fontsize=9,
            arrowprops={"arrowstyle": "->", "color": "#444"},
        )

    _apply_scale(ax, "x", xscale, log_base, xlinthresh)
    _apply_scale(ax, "y", yscale, log_base, ylinthresh)

    if x_is_time:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        fig.autofmt_xdate()

    ax.set_title(spec["title"])
    ax.set_xlabel(spec["xlabel"])
    ax.set_ylabel(spec["ylabel"])
    ax.grid(True, alpha=0.3)
    handles, labels = ax.get_legend_handles_labels()
    if any(labels):
        ax.legend()
    fig.tight_layout()

    # Chart directory: spec field, then SRE_INVESTIGATION. A path ending in
    # ".md" uses the parent directory so an older caller still writes the PNG.
    target = spec.get("investigation") or os.environ.get("SRE_INVESTIGATION")
    if not target:
        _die("missing 'investigation': the chart directory")
    inv_dir = os.path.expanduser(str(target))
    if inv_dir.endswith(".md"):
        inv_dir = os.path.dirname(inv_dir)
    if not os.path.isdir(inv_dir):
        _die(f"investigation directory not found: {inv_dir}")

    base = str(spec["filename"]).strip()
    if base.endswith(".png"):
        base = base[:-4]
    if not base or "/" in base:
        _die("'filename' must be a bare name like 'api-p95-prod-vs-staging'")

    out_dir = os.path.join(inv_dir, "graphs")
    os.makedirs(out_dir, exist_ok=True)
    abs_path = os.path.join(out_dir, f"{base}.png")
    fig.savefig(abs_path, dpi=130, bbox_inches="tight")
    plt.close(fig)

    rel = f"graphs/{base}.png"
    print(f"![{spec['title']}]({rel})")
    print(abs_path, file=sys.stderr)


if __name__ == "__main__":
    main()
