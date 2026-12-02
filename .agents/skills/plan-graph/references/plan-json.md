# Plan JSON

[`render_plan.py`](../scripts/render_plan.py) reads one JSON object. This example uses fictional tickets and assignees.

```json
{
  "id": "plan:demo-kite-catalog",
  "title": "Add a CSV import for the Acme kite catalog",
  "updated": "2099-01-01",
  "root": {"id": "DEMO-1", "url": "https://example.com/issue/DEMO-1"},
  "focus": "DEMO-3",
  "problem": "Demo users enter each kite by hand.",
  "end_state": ["Demo users can import kite records from a CSV."],
  "out_of_scope": ["Importing kite photos."],
  "nodes": [
    {
      "id": "DEMO-2",
      "title": "Parse the catalog CSV",
      "url": "https://example.com/issue/DEMO-2",
      "kind": "pr",
      "status": "completed",
      "assignee": "Example Reviewer",
      "done_when": "The importer reads each required column from the CSV."
    },
    {
      "id": "DEMO-3",
      "title": "Validate catalog rows",
      "url": "https://example.com/issue/DEMO-3",
      "kind": "pr",
      "status": "started",
      "assignee": "Example Developer",
      "done_when": "The importer reports the row number of each invalid kite.",
      "depends_on": ["DEMO-2"]
    }
  ]
}
```

## Plan fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | What the graph shows: `plan:<id>` for a plan, or the starting ticket's identifier for a trace. The page shows it in code font under the title. |
| `title` | yes | The page title. |
| `nodes` | yes | One node per step. At least one. |
| `updated` | no | The date the JSON was built, as `YYYY-MM-DD`. |
| `root` | no | The plan's root ticket, as `id` and `url`. The page links it under the title. The script rejects a root whose `id` is also a node, because the root is the plan's header, not a step. |
| `focus` | no | A node id. The page rings that node. The script rejects an id that isn't a node. |
| `problem`, `end_state` | no | Shown above the graph. Each is a string, shown as a paragraph, or a list of strings, shown as bullets. |
| `out_of_scope`, `open_questions` | no | Shown below the graph, as a paragraph or as bullets. |
| `not_drawn` | no | Identifiers of connected tickets the trace left out. The page lists them below the graph. |

## Node fields

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | The Linear identifier. A draft step has no ticket yet. Give it a short id such as `n4`. |
| `title` | yes | The ticket title. |
| `url` | no | The ticket URL. A node without one is a dashed draft node. |
| `kind` | no | `pr`, `ops`, `bug`, `spike`, or `decision`, from [**linear-ticket**](../../linear-ticket/SKILL.md), or `external` for a blocker outside the plan. Use `spike` and `decision` when tracing tickets or drawing older records. Never `plan`, because a root ticket isn't a node. A node without `kind` shows only its state. |
| `status` | no | Linear's `statusType`: `triage`, `backlog`, `unstarted`, `started`, `completed`, or `canceled`. The default is `unstarted`. |
| `assignee` | no | A display name. |
| `done_when` | no | Shown when you hover over the node and in its detail panel. |
| `depends_on` | no | Ids of nodes in the same file that this step waits on. The script rejects an unknown id, a self-dependency, and a cycle. |

## States

The script derives each node's state. Don't set it yourself.

| State | When |
|---|---|
| Draft | The node has no `url`. |
| Done | `status` is `completed`. |
| In progress | `status` is `started`. |
| Canceled | `status` is `canceled`. A canceled step doesn't block the steps that wait on it. |
| Ready | Every step it waits on is done or canceled. |
| Waiting | At least one step it waits on is still open. |
