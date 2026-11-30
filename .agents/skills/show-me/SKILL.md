---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, resource trees, and focused HTML artifacts. General-purpose, with examples geared toward infrastructure work (Kubernetes/GitOps, ETL/Temporal, IaC, observability). Trigger via /show-me or "show me".
disable-model-invocation: true
---

Help the user understand the current topic of conversation visually. Skip the preamble and keep prose brief. Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
reconcile(desired, actual)
  if actual == desired
    return NoChange
  apply(diff(desired, actual))
  requeue(after = backoff)
```

- Show runtime control flow as a call tree:

```text
ingest
  data_broker.enqueue
  etl_operator.run
    parse
    embed
    write_destination
  completion_listener.notify
```

- Show system structure as a resource or component tree, including the boundaries that matter:

```text
app-of-apps
  appset: platform            (per-plane generator)
    app: etl-operator
      Deployment              (values: base + plane override)
      HPA
      ServiceAccount          (IRSA / workload-identity)
```

- Show file or module responsibility as a shallow tree:

```text
infra/
├── operators/   # Go K8s controllers
├── charts/      # Helm charts
├── temporal/    # worker apps
└── pulumi/      # cloud resources
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant Rel as releases
    participant Argo as ArgoCD
    participant K8s as cluster
    Rel->>Argo: pin image + chart
    Argo->>K8s: sync
    K8s-->>Argo: healthy / degraded
```

- Show topology, a state machine, or a timeline with Mermaid when that fits the point:

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Provisioning
    Provisioning --> Ready
    Provisioning --> Failed
    Failed --> Provisioning: retry
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a manifest or values change:

```diff
 resources:
   requests:
-    cpu: "250m"
+    cpu: "500m"
   limits:
-    memory: "512Mi"
+    memory: "1Gi"
```

For an IaC plan:

```diff
 aws_instance.app
~  instance_type = "t3.large" -> "t3.xlarge"
+aws_ebs_volume.app_data (new)
```

For a resource-tree change (what a sync adds or removes):

```diff
 app: etl-operator
   Deployment
+  PodDisruptionBudget
-  legacy CronJob
```

For a call-tree or control-flow change:

```diff
 etl_operator.run
   parse
+  embed
   write_destination
-  notify
+  completion_listener.notify
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: etl-operator
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: etl-operator
```

- For a topology, dashboard, architecture, or comparison too dense for Mermaid, write one focused HTML file: a diagram, an infographic, or a short slide deck, whichever fits the point. Use real service and plane names, and support desktop and mobile. Build and deliver it per the `html-page` skill (`../html-page/SKILL.md` from this file).

### mermaid in the terminal

pi renders Mermaid as Unicode box-drawing art in the TUI. A diagram that is
**wider than the pane silently falls back to a raw code block**, so budget for a
narrow pane (~80 columns, often less in a split) and keep diagrams skinny:

- Prefer `flowchart TD` over `LR` — a chain of long node labels grows the width
  in `LR` but only the height in `TD`.
- In sequence diagrams, width grows with every participant and the longest
  message on each hop: keep to ≤3 participants, use short aliases
  (`participant PC as coordinator`), and keep message labels terse. Prefer a
  flowchart or call tree when more parties are involved.
- Only `flowchart`/`graph`, `sequenceDiagram`, `stateDiagram`, `classDiagram`,
  and `erDiagram` render in the terminal. `gantt`, `pie`, `journey`, `mindmap`,
  etc. always fall back to a code block — use an HTML artifact for those.
- If a diagram needs long real names or many nodes to make its point, don't
  shrink it into uselessness: switch to a shallow tree, a call tree, or an HTML
  artifact instead.

### guidance

Place each visual next to the short text it supports. In Mermaid diagrams,
prefer short aliases for long service names (define the alias, keep the full
name in the surrounding prose). Keep only the services, resources, states, files, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

When something behaves differently across environments or planes (for example multi-tenant SaaS, single-tenant, or customer VPC), say which one a diagram applies to, or show a small side-by-side when the difference is the point.

Any `kubectl`/`helm`/`terraform` shown for illustration should be read-only or plan/diff/dry-run — never a mutating command. Use placeholders for secrets, tokens, and kubeconfig contents.

You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the user.
