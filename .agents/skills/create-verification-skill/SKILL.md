---
name: create-verification-skill
description: Establish a repository's working validation path and write a project-local skill that helps agents verify changes and show evidence. Use when asked to create or repair a repo-specific verification skill, not for an ordinary test run.
disable-model-invocation: true
---

# Create a project verification skill

Produce a skill grounded in a validation path you have actually run in the target project. The skill should let the next agent reproduce the check, diagnose common failures, and report what the check proved.

## Discover the path

1. Read the project's agent instructions and search the current tree and relevant git history for an existing verification skill or retired workflow. If a skill already exists, run it end to end as written. If it works and gives agents sufficient proof of their changes, report that result and stop. Update it only for a meaningful gap you found.
2. Identify the project's supported local development environment and validation entry points. Check the README and contributor docs, task runners, package scripts, test configuration, container or devcontainer files, CI jobs, and setup scripts as relevant. Trace commands to what they actually execute; a documented command alone is not proof that it works.
3. Map which existing validation commands apply to each type of change in the project. Record prerequisites, required services and credentials, startup and readiness signals, fixtures or seed data, commands, expected results, and shutdown or cleanup steps. Distinguish a quick targeted check from broader checks when the project supports both.

## Prove and map it

Bring up the development environment and run the selected validation path. Capture the exact commands, exit status, and decisive output or artifact for each check. Keep a record of issues encountered along the way, including the symptom, relevant logs, and any recovery attempted, so the skill can explain how to troubleshoot them. Where a service is involved, confirm readiness and exercise a representative request or workflow; a running process alone is insufficient. Note the revision, environment assumptions, and test data needed to reproduce the result.

Investigate failures enough to separate a broken workflow from a missing prerequisite, environment issue, or product failure. Record fixes and diagnostic commands that worked. Stop when the path is proven or the remaining blocker is clear. Do not describe an unrun command as verified.

## Write the project-local skill

Create or update `.agents/skills/<name>/SKILL.md` in the target repository, following its existing skill conventions. Keep project-specific scripts and references beside it. The skill should include:

- When to use it and which change types its checks cover.
- Prerequisites and a reproducible sequence to start the environment, wait for readiness, run targeted and relevant broader checks, and clean up.
- What passing looks like, including the observable behavior and any limitations of the checks.
- Debugging and troubleshooting for failures encountered or supported by the project's tooling: where to read logs, how to inspect failing services or tests, how to reset disposable state, and when to stop and report a blocker. Avoid speculative fixes presented as facts.
- A reporting contract: the agent gives the user the exact commands it ran, pass or fail status, the decisive output or artifact, and any checks it could not run. Evidence must come from the current run, not from the skill's example or a previous agent's result.

Use only commands and expected outcomes supported by the project and your observations. Validate the finished skill's syntax and follow its workflow end to end; the proving run may serve as that validation if the written steps match it. Report the skill's location and the evidence from your run.

If no validation path can be proven, tell the user explicitly **there is no proven validation path yet**. Include the candidates attempted, their results, the blocker, and what would make a path testable. Do not imply that a newly written skill, a CI configuration, or a passing build alone proves behavior that was not exercised. If a skill is still useful, label its unproven steps and limitations plainly.
