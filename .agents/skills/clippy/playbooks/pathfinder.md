### Pathfinder

**You own the plan. Understand the problem before you draft a step, and keep the plan in Linear.**

Pathfinder turns work too big for one PR or one operational action into a dependency graph of Linear tickets. Linear holds the plan. A root ticket describes the problem and the end state. Each step is a sub-issue of the root, and a `blockedBy` relation sets each dependency. Every ticket in the plan carries a `plan:<id>` label, and decisions are comments on the root. The HTML page is a view of the plan. Draw it again from Linear each time you show it. [../references/plan-record.md](../references/plan-record.md) has the conventions.

Arguments: a description of the work, or a plan id to resume.

1. **Size the work.** If one PR or one operational action covers it, say so and stop. Work it directly, or route it to the matching playbook. If the user only wants to view a saved plan, go to step 8. To update a saved plan, read it from Linear and ask what changed if the request doesn't say. Apply the prerequisite check in step 3 before drafting the revision.
2. **Check Linear.** If no Linear connection is available, write `Linear: not available`. Plan through step 5 and deliver the draft page. Don't write the tickets anywhere else.
3. **Understand before you plan.** Finding the facts is your job. Read the code, tickets, incidents, docs, and earlier `plan:` labels that touch the problem. If there are several independent sources, read them in parallel ([**principle-delegate-for-efficiency**](../../principle-delegate-for-efficiency/SKILL.md)). Then plan with the user in rounds. Use the frontier and recommended answers from [**grilling**](../../grilling/SKILL.md). Settle these, in order:
   - **Problem.** Who or what is hurt, how, and the evidence. Keep the claim to what you read ([**principle-scope-evidence-to-claim**](../../principle-scope-evidence-to-claim/SKILL.md)).
   - **End state.** Conditions anyone can check that mean the plan is done, such as "no job type dispatches through Redis", not "migration complete".
   - **Out of scope.** Work the user rules out, and where it goes instead.
   - **Constraints.** Deadlines, freezes, owning teams, and how much risk the user accepts.

   Write the problem and the end state back to the user in two or three sentences each. Don't draft steps until the user confirms them.

   **Resolve planning prerequisites.** Bring every required spike and decision to the user before you draft or draw the plan.

   - For each spike, state the question, the time box, and the result you need. Ask the user to run it or agree with them on who will run it.
   - For each decision, present the options and your recommendation. Discuss the decision with the user until they make the choice.
   - If later steps depend on a new or changed interface, use [**principle-design-it-twice**](../../principle-design-it-twice/SKILL.md) to compare designs before asking the user to choose.

   Wait for the spike results and the user's decisions before drafting or drawing the plan. Keep the plan-wide decisions on the root, and carry each accepted decision into the body of every step whose implementation or verification it changes. If another prerequisite comes up during drafting or review, pause and resolve it with the user before continuing.
4. **Draft and test the handoff.** Use one [**linear-ticket**](../../linear-ticket/SKILL.md) ticket of kind `pr`, `ops`, or `bug` per step. Split a step that is bigger. Give each step a title, a kind, a ticket body, and its actual dependencies. Keep the graph's **Done when** summary short; it is not the ticket body. A step depends on another only when it can't start or can't finish without it. Leave out edges that only show a preferred order.
   - In the body, state why the step matters, where to start in the current system (a verified entry point, owning component, or predecessor output), the decisions and scope boundaries that affect this step, and a concrete way to prove it works. Name the predecessor output needed, not just its issue ID. Link evidence or prior art where it saves a lookup. Don't prescribe a design the user didn't choose.
   - **Fresh-agent test:** With the grilling transcript and graph closed, read the candidate ticket and the predecessors it explicitly names. Could a fresh agent start once those predecessors are done, without guessing at a decision already made? Can a reviewer tell what evidence will satisfy **Done when**? If either answer is no, close the gap before approval: look up a missing fact, write down a settled decision, or return to step 3 for an unsettled prerequisite. Add only the detail needed to pass.
   - Put an irreversible operation after the step that validates it.
   - Map every end-state condition to the step that makes it true. A condition with no step is a gap. Add a step, or move the condition to Out of scope.
   - Use an `external` step only for a PR, operational action, or bug fix that someone outside the plan owns. Name its owner.
5. **Show the draft and revise it.** Write the draft as plan JSON, with draft ids such as `n1` and `n2`. Draw it with [**plan-graph**](../../plan-graph/SKILL.md). Show the draft ticket bodies alongside the graph, keyed by the same ids, so the user can review both without opening the grilling transcript. Revise both after each round of changes and rerun the fresh-agent test on affected steps. Stop when the user approves the graph and ticket drafts.
6. **Confirm the write.** Creating tickets posts on the user's behalf, so pause. Generate the plan id as [../references/plan-record.md](../references/plan-record.md) describes. Confirm the plan id, the team for the root and for each step, the project if there is one, and the assignees. Say what you will create: the label, the root ticket, the number of steps, and the first decision comment.
7. **Write the plan to Linear** in this order. Record each identifier when Linear returns it.
   1. Create the `Plan` label group if it is missing, then the `plan:<id>` label. If Linear refuses either one, stop before you create anything else. Name the label, and say that a workspace admin may need to create it. Don't fall back to a team label.
   2. Create the root ticket with [**linear-ticket**](../../linear-ticket/SKILL.md), as [../references/plan-record.md](../references/plan-record.md) describes, and add the label. Put the root ticket's URL in the label's description.
   3. Create one sub-issue of the root per step, in dependency order. Use the approved ticket body, converting draft ids to Linear links where needed. Preserve the handoff detail when applying linear-ticket and the step additions in [../references/plan-record.md](../references/plan-record.md). The approval in step 6 covers the root and every step. Before you create a ticket, search `list_issues` for the label and the title. Reuse a match instead of creating a duplicate.
   4. Add the `blockedBy` relations.
   5. Post the first decision comment on the root. It lists the decisions made while planning.

   If a write fails, stop and report what exists. When you run this step again, it creates only the missing pieces.
8. **Draw the plan from Linear.** Draw it with [**plan-graph**](../../plan-graph/SKILL.md) from the root ticket or the `plan:<id>` label, not from a local JSON file. If plan-graph returns a new artifact URL, patch the root ticket's **Page** line to that URL. Add the line if it is missing.
9. **Change the plan in Linear first.** Resolve any prerequisites in step 3 and apply the step rules in step 4 before you save or draw the revision. Add a step as a sub-issue of the root, with the label. Add or remove relations. Cancel a dropped step instead of deleting it. If the problem, the end state, the scope, or the open questions change, patch the root's description. Post a decision comment on the root for each change. Then run step 8. Confirm each write with the user, as in step 6.
10. **Close the plan.** When every step is done or canceled, or the user abandons the plan, ask the user to confirm the close. Then follow **Closing the plan** in [../references/plan-record.md](../references/plan-record.md): post the outcome as a decision comment, close the root ticket yourself, and retire the label. Don't wait for Linear to close the root, because that setting varies by team.
11. **Name what you didn't check** ([**principle-name-what-you-didnt-check**](../../principle-name-what-you-didnt-check/SKILL.md)): tickets you couldn't read, relations you couldn't load, and teams the plan touches that you didn't consult.

**Reply:** the plan id, where the page was delivered, the root ticket link, the tickets you created or changed, the steps that are ready to start, and the open questions.
