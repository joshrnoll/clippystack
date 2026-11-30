#!/usr/bin/env python3
"""Render a plan JSON file as html-page body content with a horizontal dependency graph.

Usage: render_plan.py <plan.json> [content.html]

The JSON shape is in ../references/plan-json.md. Each step is one node. A node's
column is its dependency depth, so it sits to the right of every step it waits
on, and the graph scrolls horizontally. A node without a url is a dashed draft
node. A click on a node opens a panel under the graph with the step's full
title, details, and ticket link. Nodes never link to a ticket themselves, so a
click keeps the reader on the page. Without the script, the panel lists every
step's details.

The output is body-level HTML for html-page's build_page.py. Without an output
path, the script writes to stdout. An invalid plan exits 1 with one line per
problem. An unreadable file exits 2.
"""
import html
import json
import pathlib
import sys

NODE_W = 232
NODE_H = 112
GAP_X = 72
GAP_Y = 20
PAD = 12

KINDS = ("pr", "ops", "bug", "spike", "decision", "external")
STATUS = {
    "todo": "todo",
    "backlog": "todo",
    "unstarted": "todo",
    "triage": "todo",
    "active": "active",
    "started": "active",
    "done": "done",
    "completed": "done",
    "canceled": "canceled",
    "cancelled": "canceled",
    "duplicate": "canceled",
}
RESOLVED = {"done", "canceled"}
STATE_LABEL = {
    "done": "Done",
    "active": "In progress",
    "ready": "Ready",
    "waiting": "Waiting",
    "canceled": "Canceled",
    "draft": "Draft",
}


class PlanError(Exception):
    def __init__(self, problems):
        super().__init__("\n".join(problems))
        self.problems = problems


def validate(plan):
    problems = []
    if not isinstance(plan, dict):
        raise PlanError(["plan must be a JSON object"])
    for key in ("id", "title"):
        if not isinstance(plan.get(key), str) or not plan[key].strip():
            problems.append(f"plan.{key} must be a nonempty string")
    nodes = plan.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        problems.append("plan.nodes must be a nonempty list")
        raise PlanError(problems)
    seen = set()
    for index, node in enumerate(nodes):
        where = f"nodes[{index}]"
        if not isinstance(node, dict):
            problems.append(f"{where} must be an object")
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id.strip():
            problems.append(f"{where}.id must be a nonempty string")
            continue
        where = f"node {node_id}"
        if node_id in seen:
            problems.append(f"{where} appears more than once")
        seen.add(node_id)
        if not isinstance(node.get("title"), str) or not node["title"].strip():
            problems.append(f"{where} needs a title")
        if node.get("kind") is not None and node["kind"] not in KINDS:
            problems.append(f"{where} kind must be one of {', '.join(KINDS)}")
        if str(node.get("status", "todo")).lower() not in STATUS:
            problems.append(f"{where} has unknown status {node.get('status')!r}")
        deps = node.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            problems.append(f"{where} depends_on must be a list of node ids")
    root = plan.get("root")
    if root is not None:
        if not isinstance(root, dict) or not all(isinstance(root.get(k), str) and root[k] for k in ("id", "url")):
            problems.append("plan.root must be an object with an id and a url")
        elif root["id"] in seen:
            problems.append(f"root {root['id']} is also a node. The root ticket is the plan's header, not a step")
    for key in ("end_state", "out_of_scope", "open_questions"):
        value = plan.get(key)
        if value is not None and not isinstance(value, (str, list)):
            problems.append(f"plan.{key} must be a string or a list of strings")
    if plan.get("focus") is not None and plan["focus"] not in seen:
        problems.append(f"focus {plan['focus']!r} is not a node id")
    not_drawn = plan.get("not_drawn", [])
    if not isinstance(not_drawn, list) or not all(isinstance(i, str) for i in not_drawn):
        problems.append("plan.not_drawn must be a list of ticket identifiers")
    if problems:
        raise PlanError(problems)
    for node in nodes:
        for dep in node.get("depends_on", []):
            if dep not in seen:
                problems.append(f"node {node['id']} depends on unknown node {dep}")
            elif dep == node["id"]:
                problems.append(f"node {node['id']} depends on itself")
    if problems:
        raise PlanError(problems)


def layout(nodes):
    """Return {id: (column, row)}. Column is the longest dependency chain before the node."""
    order = {node["id"]: index for index, node in enumerate(nodes)}
    deps = {node["id"]: list(dict.fromkeys(node.get("depends_on", []))) for node in nodes}
    dependents = {node_id: [] for node_id in deps}
    for node_id, wanted in deps.items():
        for dep in wanted:
            dependents[dep].append(node_id)

    remaining = {node_id: len(wanted) for node_id, wanted in deps.items()}
    queue = [node_id for node_id in deps if remaining[node_id] == 0]
    topo = []
    while queue:
        node_id = queue.pop(0)
        topo.append(node_id)
        for child in dependents[node_id]:
            remaining[child] -= 1
            if remaining[child] == 0:
                queue.append(child)
    if len(topo) != len(deps):
        stuck = sorted((n for n in deps if n not in topo), key=order.get)
        raise PlanError([f"dependency cycle among: {', '.join(stuck)}"])

    column = {}
    for node_id in topo:
        column[node_id] = max((column[d] + 1 for d in deps[node_id]), default=0)

    columns = {}
    for node_id in sorted(deps, key=order.get):
        columns.setdefault(column[node_id], []).append(node_id)

    row = {}
    for col in sorted(columns):
        def weight(node_id):
            parents = [row[d] for d in deps[node_id] if d in row]
            center = sum(parents) / len(parents) if parents else order[node_id]
            return (center, order[node_id])

        for index, node_id in enumerate(sorted(columns[col], key=weight)):
            row[node_id] = index
    return {node_id: (column[node_id], row[node_id]) for node_id in deps}


def states(nodes):
    status = {n["id"]: STATUS[str(n.get("status", "todo")).lower()] for n in nodes}
    result = {}
    for node in nodes:
        node_id = node["id"]
        if not node.get("url"):
            result[node_id] = "draft"
        elif status[node_id] != "todo":
            result[node_id] = status[node_id]
        elif all(status[d] in RESOLVED for d in node.get("depends_on", [])):
            result[node_id] = "ready"
        else:
            result[node_id] = "waiting"
    return result


def esc(value):
    return html.escape(str(value), quote=True)


def edge_path(source, target):
    (c1, r1), (c2, r2) = source, target
    x1 = PAD + c1 * (NODE_W + GAP_X) + NODE_W
    y1 = PAD + r1 * (NODE_H + GAP_Y) + NODE_H / 2
    x2 = PAD + c2 * (NODE_W + GAP_X) - 1
    y2 = PAD + r2 * (NODE_H + GAP_Y) + NODE_H / 2
    bend = GAP_X * 0.6
    return f"M{x1:g} {y1:g} C{x1 + bend:g} {y1:g} {x2 - bend:g} {y2:g} {x2:g} {y2:g}"


def node_html(node, index, state, col, row, focus):
    left = PAD + col * (NODE_W + GAP_X)
    top = PAD + row * (NODE_H + GAP_Y)
    kind = node.get("kind")
    footer = [esc(kind)] if kind else []
    footer.append(esc(STATE_LABEL[state]))
    if node.get("assignee"):
        footer.append(esc(node["assignee"]))
    inner = (
        f'<span class="pf-key">{esc(node["id"])}</span>'
        f'<span class="pf-title">{esc(node["title"])}</span>'
        f'<span class="pf-foot">{" · ".join(footer)}</span>'
    )
    style = f'style="left:{left}px;top:{top}px" data-pf="{index}"'
    classes = f"pf-node pf-{state}"
    if kind == "external":
        classes += " pf-external"
    if node["id"] == focus:
        classes += " pf-focus"
    tip = esc(node.get("done_when") or node["title"])
    return f'<div class="{classes}" {style} title="{tip}" tabindex="0" role="button">{inner}</div>'


def detail_html(node, index, state, dependents, titles):
    meta = [esc(node["id"])]
    if node.get("kind"):
        meta.append(esc(node["kind"]))
    meta.append(esc(STATE_LABEL[state]))
    if node.get("assignee"):
        meta.append(esc(node["assignee"]))
    parts = [
        f'<p class="pf-key">{" · ".join(meta)}</p>',
        f'<p class="pf-detail-title">{esc(node["title"])}</p>',
    ]
    if node.get("done_when"):
        parts.append(f'<p><strong>Done when:</strong> {esc(node["done_when"])}</p>')
    for label, ids in (("Waits on", list(dict.fromkeys(node.get("depends_on", [])))), ("Blocks", dependents)):
        if ids:
            items = "".join(f"<li><code>{esc(i)}</code> {esc(titles[i])}</li>" for i in ids)
            parts.append(f'<p class="pf-rel">{label}</p><ul>{items}</ul>')
    if node.get("url"):
        parts.append(
            f'<p><a href="{esc(node["url"])}" target="_blank" rel="noopener noreferrer">'
            f'Open {esc(node["id"])} ↗</a></p>'
        )
    else:
        parts.append('<p class="pf-rel">Draft. No ticket yet.</p>')
    return f'<section class="pf-detail" data-pf="{index}">{"".join(parts)}</section>'


def section(heading, body):
    return f"<h2>{esc(heading)}</h2>\n{body}\n" if body else ""


def bullets(items):
    items = [i for i in items or [] if str(i).strip()]
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>" if items else ""


def paragraph(text):
    return f"<p>{esc(text)}</p>" if text and str(text).strip() else ""


def text_or_bullets(value):
    return bullets(value) if isinstance(value, list) else paragraph(value)


CSS = """<style>
  body { max-width: 1400px; }
  .pf-prose { max-width: 92ch; }
  .pf-meta { color: var(--muted); font-size: 0.85em; margin: -0.4em 0 1.2em; }
  .pf-meta code { font-size: 0.95em; }
  .pf-draft-note { border-left: 3px solid var(--warn); padding: 0.3em 0.9em; background: var(--surface); border-radius: 0 8px 8px 0; }
  .pf-legend { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 0.8em; color: var(--muted); margin: 0 0 0.8em; padding: 0; list-style: none; }
  .pf-legend li { margin: 0; display: flex; align-items: center; gap: 6px; }
  .pf-swatch { width: 12px; height: 12px; border-radius: 3px; border: 2px solid var(--pf-c); display: inline-block; }
  .pf-scroll { overflow-x: auto; overflow-y: hidden; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); padding: 8px; -webkit-overflow-scrolling: touch; }
  .pf-graph { position: relative; }
  .pf-graph svg { position: absolute; left: 0; top: 0; overflow: visible; }
  .pf-edge { fill: none; stroke: var(--border-strong); stroke-width: 2; }
  .pf-edge.pf-edge-done { stroke: color-mix(in srgb, var(--ok) 55%, transparent); }
  .pf-arrow { fill: var(--border-strong); }
  .pf-node { position: absolute; box-sizing: border-box; width: """ + str(NODE_W) + """px; height: """ + str(NODE_H) + """px;
    display: flex; flex-direction: column; gap: 2px; padding: 8px 10px 8px 12px; border-radius: 8px;
    background: var(--bg); border: 1px solid var(--border-strong); border-left: 5px solid var(--pf-c);
    color: var(--fg); text-decoration: none; font-size: 13px; line-height: 1.3; overflow: hidden; }
  .pf-node:hover { border-color: var(--link); border-left-color: var(--pf-c); }
  .pf-node:focus-visible { outline: 2px solid var(--link); outline-offset: 2px; }
  .pf-key { font-family: var(--monofont); font-size: 11px; color: var(--muted); }
  .pf-title { color: var(--heading); font-weight: 600; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .pf-foot { margin-top: auto; font-size: 11px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .pf-done { --pf-c: var(--ok); }
  .pf-active { --pf-c: var(--cat-4); }
  .pf-ready { --pf-c: var(--cat-1); }
  .pf-waiting { --pf-c: var(--muted); }
  .pf-canceled { --pf-c: var(--muted); opacity: 0.55; }
  .pf-canceled .pf-title { text-decoration: line-through; }
  .pf-draft { --pf-c: var(--cat-3); }
  .pf-external .pf-key::after { content: " · outside this plan"; }
  .pf-node.pf-focus { outline: 2px solid var(--link); outline-offset: 3px; }
  .pf-legend .pf-ring { width: 12px; height: 12px; border-radius: 3px; outline: 2px solid var(--link); outline-offset: 1px; display: inline-block; }
  .pf-note { color: var(--muted); font-size: 0.85em; margin-top: 0.8em; }
  .pf-node.pf-draft, .pf-draft .pf-swatch { border-style: dashed; border-left-style: solid; }
  .pf-node { cursor: pointer; }
  .pf-node[aria-current] { border-color: var(--link); background: color-mix(in srgb, var(--link) 10%, var(--bg)); }
  .pf-details { margin-top: 10px; padding: 10px 14px; min-height: 7em; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); }
  .pf-details p { margin: 0.25em 0; }
  .pf-details ul { margin: 0.1em 0 0.4em; }
  .pf-hint, .pf-rel { color: var(--muted); font-size: 0.9em; }
  .pf-detail-title { color: var(--heading); font-weight: 600; font-size: 1.05em; }
  .pf-detail:not([hidden]) ~ .pf-detail:not([hidden]) { border-top: 1px solid var(--border); margin-top: 0.6em; padding-top: 0.6em; }
</style>"""

SCRIPT = """<script>
(function () {
  var panel = document.querySelector(".pf-details");
  if (!panel) return;
  var nodes = document.querySelectorAll(".pf-node[data-pf]");
  var details = panel.querySelectorAll(".pf-detail");
  var hint = panel.querySelector(".pf-hint");
  var current = null;
  function show(index) {
    current = index;
    details.forEach(function (d) { d.hidden = d.dataset.pf !== index; });
    hint.hidden = index !== null;
    nodes.forEach(function (n) {
      if (n.dataset.pf === index) n.setAttribute("aria-current", "true");
      else n.removeAttribute("aria-current");
    });
  }
  function toggle(node) { show(current === node.dataset.pf ? null : node.dataset.pf); }
  nodes.forEach(function (n) {
    n.addEventListener("click", function () { toggle(n); });
    n.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(n); }
    });
  });
  show(panel.dataset.focus === undefined ? null : panel.dataset.focus);
})();
</script>"""


def render(plan):
    validate(plan)
    nodes = plan["nodes"]
    pos = layout(nodes)
    state = states(nodes)
    cols = max(c for c, _ in pos.values()) + 1
    rows = max(r for _, r in pos.values()) + 1
    width = PAD * 2 + cols * NODE_W + (cols - 1) * GAP_X
    height = PAD * 2 + rows * NODE_H + (rows - 1) * GAP_Y

    edges = []
    for node in nodes:
        for dep in dict.fromkeys(node.get("depends_on", [])):
            done = " pf-edge-done" if state[dep] == "done" else ""
            edges.append(
                f'<path class="pf-edge{done}" d="{edge_path(pos[dep], pos[node["id"]])}" '
                f'marker-end="url(#pf-arrow)"/>'
            )
    svg = (
        f'<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" aria-hidden="true">'
        '<defs><marker id="pf-arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" '
        'markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path class="pf-arrow" d="M0 0 L10 5 L0 10 z"/>'
        "</marker></defs>" + "".join(edges) + "</svg>"
    )
    focus = plan.get("focus")
    cards = "\n".join(node_html(n, i, state[n["id"]], *pos[n["id"]], focus) for i, n in enumerate(nodes))
    titles = {n["id"]: n["title"] for n in nodes}
    dependents = {n["id"]: [] for n in nodes}
    for n in nodes:
        for dep in dict.fromkeys(n.get("depends_on", [])):
            dependents[dep].append(n["id"])
    focus_attr = ""
    if focus:
        focus_attr = f' data-focus="{next(i for i, n in enumerate(nodes) if n["id"] == focus)}"'
    details = (
        f'<div class="pf-details"{focus_attr} aria-live="polite">'
        '<p class="pf-hint" hidden>Click a step to see its full title and open its ticket.</p>'
        + "".join(detail_html(n, i, state[n["id"]], dependents[n["id"]], titles) for i, n in enumerate(nodes))
        + "</div>"
    )

    counts = {}
    for value in state.values():
        counts[value] = counts.get(value, 0) + 1
    live = [n for n in nodes if state[n["id"]] != "canceled"]
    summary = f"{counts.get('done', 0)} of {len(live)} steps done"
    for key in ("active", "ready", "waiting", "draft"):
        if counts.get(key):
            summary += f" · {counts[key]} {STATE_LABEL[key].lower()}"

    meta = [f"<code>{esc(plan['id'])}</code>", esc(summary)]
    if plan.get("updated"):
        meta.append(f"updated {esc(plan['updated'])}")
    if plan.get("root"):
        meta.append(
            f'<a href="{esc(plan["root"]["url"])}" target="_blank" rel="noopener noreferrer">'
            f'root ticket {esc(plan["root"]["id"])}</a>'
        )

    legend_states = [s for s in ("done", "active", "ready", "waiting", "canceled", "draft") if counts.get(s)]
    legend = "".join(
        f'<li class="pf-{s}"><span class="pf-swatch"></span>{STATE_LABEL[s]}</li>' for s in legend_states
    )
    if focus:
        legend += f'<li><span class="pf-ring"></span>Started from {esc(focus)}</li>'
    legend += "<li>Each arrow points at the step that waits</li>"

    draft_note = ""
    if counts.get("draft"):
        draft_note = '<p class="pf-draft-note">Draft. Dashed steps have no ticket yet.</p>'

    not_drawn = plan.get("not_drawn") or []
    note = ""
    if not_drawn:
        note = (
            f'<p class="pf-note">Connected but not drawn: {esc(", ".join(not_drawn))}. '
            "The trace stopped at its size limit.</p>"
        )

    prose = (
        section("Problem", paragraph(plan.get("problem")))
        + section("End state", text_or_bullets(plan.get("end_state")))
    )
    after = (
        section("Out of scope", text_or_bullets(plan.get("out_of_scope")))
        + section("Open questions", text_or_bullets(plan.get("open_questions")))
    )
    return (
        f"{CSS}\n"
        f'<div class="pf-prose">\n<h1>{esc(plan["title"])}</h1>\n'
        f'<p class="pf-meta">{" · ".join(meta)}</p>\n{draft_note}\n{prose}</div>\n'
        f"<h2>Steps</h2>\n"
        f'<ul class="pf-legend">{legend}</ul>\n'
        f'<div class="pf-scroll"><div class="pf-graph" style="width:{width}px;height:{height}px">\n'
        f"{svg}\n{cards}\n</div></div>\n{details}\n{note}\n"
        f'<div class="pf-prose">\n{after}</div>\n{SCRIPT}\n'
    )


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        plan = json.loads(pathlib.Path(argv[1]).read_text())
    except (OSError, json.JSONDecodeError) as error:
        print(f"render_plan.py: cannot read plan: {error}", file=sys.stderr)
        return 2
    try:
        body = render(plan)
    except PlanError as error:
        for problem in error.problems:
            print(f"render_plan.py: {problem}", file=sys.stderr)
        return 1
    if len(argv) == 3:
        pathlib.Path(argv[2]).write_text(body)
    else:
        sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
