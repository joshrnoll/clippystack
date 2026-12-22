---
name: pull-request
description: Create or update a pull request, write its description with a visual change outline, and own it as a draft until it is ready to open, meaning it is mergeable without conflicts, passing CI, has passed all bot reviews, and shows screenshots when it changes UI. Use whenever creating a new pull request, updating an existing PR, or finishing a task whose output is a PR — not only when the user names this skill or explicitly asks you to describe a PR.
disable-model-invocation: true
---

# Own a Pull Request Until It Is Ready

Create or update the pull request for the current task, describe it so a reviewer understands why the change exists and the shape of the implementation, and keep working on it until it is ready to open for human review.

A PR is **ready to open** when all four hold:

- **Mergeable:** GitHub reports no conflicts with the base branch.
- **Passing CI:** the checks on the head commit show no failures or pending results. Skipped and neutral checks do not block this status, but they do not prove the changed behavior was tested. A head commit with no checks yet is not passing, unless the repository has no CI.
- **Passed bot reviews:** every review bot the repository uses, including reviews started by a label, has reviewed the head commit, no bot's latest review requests changes, and every bot finding has been fixed or declined with a reason and its thread resolved.
- **Screenshots:** a PR that changes UI shows each changed state in a screenshot in its description. See [Screenshots](#screenshots).

Until then, the PR is yours: keep it a draft and fix whatever stands in the way. Required human approval is not part of readiness; the human review starts once you open the PR.

Run the [readiness loop](#readiness-loop) every time this skill runs, until the PR is ready or you [hand it back](#hand-the-pr-back). Creating the draft never ends the task, and no wording in a request or brief ends the loop early:

- "Stop at a draft", "keep it a draft", and "don't mark ready" skip only step 7. The PR stays a draft, and you still finish the loop.
- "Report back", "report check status", and "only write the description" ask for the final answer, which comes after the loop. Report the state the loop ended in, never checks or reviews that are still running.

Requires `gh` authenticated for the repository and Python 3 for [the readiness script](scripts/pr_readiness.py). Uploading screenshots with `gh pr edit --attach` needs `gh` 2.99 or later.

## Workflow

1. Read [the description template](references/pr_description_template.md).

2. Identify or create the pull request:
   - Never create a PR from main/master.
   - Check the worktree you most recently wrote to for a PR with `gh pr view --json url,number,title,state,isDraft,baseRefName,headRefName 2>/dev/null`.
   - If no PR exists, inspect `git status --short --branch` and the commits on the current branch.
   - Commit task-related changes when needed, push the branch with an upstream, and create the PR as a draft with `gh pr create --draft`. Follow the repository's git safety protocol, and run the [push checks](#push-checks) before the first commit and before every push.
   - If the PR already exists and is open for review, leave it open. Do not convert it back to a draft unless the user asks; still run the readiness loop below.
   - Ask the user to select a PR only when no work has recently been done on a worktree in this session and when the user did not direct the PR to be cut from a specific branch/worktree.

3. Gather only the context needed to explain the change:
   - Read the ticket and any relevant task artifacts.
   - Read the complete PR diff and enough surrounding code to understand behavior and ownership.
   - Use `gh pr view` to collect PR metadata and changed files.
   - Read and follow [**show-me**](../show-me/SKILL.md) for the visual-outline conventions to use in the PR body.
   - If the diff changes anything a user sees, such as components, pages, styles, templates, or copy, capture screenshots of each changed state now. Follow [Screenshots](#screenshots).

4. Write the PR description using the template:
   - Keep **Why the change** to exactly one sentence.
   - Keep **Special things to note** to 1-3 bullets. Prioritize reviewer warnings, migrations, compatibility constraints, deliberate omissions, or surprising decisions. Write `- None.` when there are no special considerations.
   - Make **Change outline** a compact structural view guided by the `show-me` skill rather than prose or a file-by-file changelog.
   - Include only the views that help explain this PR:
     - Kubernetes resource, Helm values, API/contract changes, plus pseudocode for reconciliation or deployment logic.
     - key data structure / type changes
     - A shallow file tree showing changed responsibilities.
     - Cloud resource topology, IAM or networking boundaries, and deployment-plane changes.
     - Call-tree, call-stack, control-flow, or data-flow changes.
   - Prefer `diff` blocks when showing changes to an existing shape. Show the complete target shape when most of it is new or diff notation would obscure ownership or order.
   - Keep each view focused on what a reviewer needs. Omit categories that did not change.
   - Add a **Screenshots** section only when the PR changes UI. Give each image a one-line caption that names the state it shows.
   - optional: if you are aware of a ticket id/url, related plan/document urls, or other relevant links, include them in the header, otherwise omit the header

5. Save and publish the description:
   - Save the description to `~/.pi/agent/pr-descriptions/{repo}/pr-{number}.md`, creating its parent directory if needed.
   - Update the PR with `gh pr edit {number} --body-file {output-path}`. When the description has screenshots, upload them in the same command, as [Upload the screenshots](#upload-the-screenshots) describes.
   - Confirm the update succeeded.

6. Get the PR ready to open. Follow [Readiness loop](#readiness-loop) until the PR is ready or you must hand it back.

7. Open the PR:
   - If any commit landed during the readiness loop, reread the diff and update the saved description and the PR body when they no longer match. Retake any screenshot whose state changed.
   - If the user asked you to stop at a draft, leave it a draft and say in the final answer that it is ready to open.
   - Otherwise, run `gh pr ready {number}` when the PR is a draft, then confirm `isDraft` is `false`.
   - If you handed the PR back instead, leave it a draft.

8. Report completion:
   - Read [the final-answer template](references/describe_pr_final_answer.md).
   - Respond using that final answer template with the PR URL, saved description path, readiness result, screenshot result, and concise list of changed files.

Always read and follow [the description template](references/pr_description_template.md). Do not expand the PR body beyond that template.

Write as one human talking to another: avoid jargon and slang, and use simple, coherent, concise language.

## Screenshots

A PR changes UI when its diff changes anything a user sees: components, pages, styles, templates, or copy. Such a PR is not ready to open until its description shows each changed state in a screenshot.

### Capture each changed state

- Follow the target repository's screenshot guidance first, such as an `AGENTS.md` note, existing Playwright screenshot patterns, or which routes to mock. Otherwise run the app locally and capture it with a browser tool or Playwright.
- Capture the states a reviewer needs: before and after for a state that changed, or each new state when nothing existed before.
- Capture dark mode too when the app supports it. Capture the error, empty, and disabled states when the change touches them.
- Save the images outside the checkout: where the repository's guidance says, or else in `~/.pi/agent/pr-descriptions/{repo}/pr-{number}/`. Never commit screenshots to the target repository, on the PR's branch or any other.

### Upload the screenshots

`gh pr edit --attach` uploads each image to GitHub and replaces the matching image reference in the body with the uploaded URL. On a private repository, only people with access to the repository can open the uploaded image.

1. In the saved description, reference each image by its absolute path, such as `![After: the Account menu with the new Billing item](/Users/me/Pictures/after.png)`.
2. Pass the same paths to `--attach`:

   ```sh
   gh pr edit {number} --body-file {output-path} --attach {image-path} --attach {image-path}
   ```

3. Read the body back with `gh pr view {number} --json body --jq .body`. Confirm that every image points at a `https://github.com/user-attachments/assets/` URL and no local path is left.
4. Write that body back to the saved description, so a later `gh pr edit --body-file` keeps the uploaded images.

If `--attach` is unavailable or fails, and a browser tool is signed in to GitHub, upload through the PR page instead:

1. Open the PR page and set each image on the file input of the new comment box, which is `#fc-new_comment_field` today.
2. Copy the `https://github.com/user-attachments/assets/` URL that GitHub writes into the comment box. Clear the box without posting the comment.
3. Put each URL in the saved description in place of the local path, then publish it with `gh pr edit {number} --body-file {output-path}`.

If neither route works, hand the PR back as [Hand the PR back](#hand-the-pr-back) describes. Do not host the images anywhere else.

## Readiness loop

### Find the review bots

List the bots that review PRs in this repository before checking readiness, so a bot that has not posted yet is not mistaken for a pass. Pass each one to the script with `--bot`.

- Collect reviewers and labels from recently merged PRs with `gh pr list --state merged --limit 20 --json reviews,labels --jq '{reviewers: [.[].reviews[].author.login] | unique, labels: [.[].labels[].name] | unique}'`. Keep the bot accounts, such as `coderabbitai`, `cubic-dev-ai`, or `copilot-pull-request-reviewer`.
- Check repository configuration for review bots, such as `.coderabbit.yaml`, `cubic.yaml`, or review workflows under `.github/workflows/`.
- **Review labels.** Some repositories start a review when a label is added, such as `agent-review:<name>`. Look for a label that many merged PRs share, a workflow that runs on the `labeled` event, or a note in `AGENTS.md` or `CONTRIBUTING.md`. Add the label to the draft yourself, even when the repository's guide says to add it when marking ready, and pass the account that posts the review, often `github-actions`, as `--bot`. The review runs once per labeling, so after every push remove the label and add it again:

  ```sh
  gh pr edit {number} --remove-label {label} && gh pr edit {number} --add-label {label}
  ```

- **Drafts.** A bot or CI workflow may skip drafts. It posts a skip notice, or on past PRs it ran only after they were marked ready. Trigger it on the draft the way it documents, such as commenting `@coderabbitai review` or requesting the bot as a reviewer. If it cannot run on a draft and the user did not ask for a draft, open the PR with `gh pr ready {number}`, keep working the loop, and say in the final answer that you opened it early and why. If the user asked for a draft, finish the rest of the loop, then hand the PR back. Name the review that needs an open PR, and the setting that would let it run on drafts if one exists, such as `reviews.check_drafts` in `cubic.yaml`.

### Check readiness

Run the script from the repository checkout, where `{skill-dir}` is the directory containing this file:

```sh
python3 {skill-dir}/scripts/pr_readiness.py {number} --bot {bot-login} --bot {bot-login} --watch 1200
```

It prints a JSON report and waits up to `--watch` seconds while checks, mergeability, or expected bot reviews of the head commit are still pending. The exit code is `0` when ready, `1` when blocked on something you must fix, `2` when still waiting after the watch window, and `3` when the PR could not be read. `blocked` and `waiting` say why.

The script treats a head commit with no checks as waiting, because CI may not have registered yet. It treats it as passing only when none of the last 10 merged PRs had checks either, or, in a repository with no merged PRs, when the PR has no `.github/workflows` folder.

Exit code `2` means run the script again, not stop. Keep watching until the PR is ready, something blocks it, or the same head commit has been waiting for 2 hours. Don't give the final answer while the script is still watching. If your harness runs it in the background, wait for it to exit before you end your turn.

### Verify the changed path ran

For a PR that changes test selection, a conditionally run workflow, or what a check covers, inspect the relevant job or step on the current head. Use its logs or test report to confirm which command, target, and case actually ran. A green aggregate job is not evidence when the affected step skipped or selected no relevant targets.

Separate CI status from change-specific verification in the handoff. For example, if a test-selection PR is green but selected zero targets, report "CI green; hosted selection behavior unverified." A focused local regression on that head can verify behavior if the acceptance criteria allow local evidence. It cannot replace required hosted or runtime evidence. If a required check of the changed behavior remains unavailable, keep the PR in draft and name the missing evidence instead of calling it ready. Do not enable unrelated jobs merely because they skipped.

### Fix what blocks it

Handle each blocker, push, and check readiness again. Every push starts new CI and needs new bot reviews, since the script counts a bot's review only when it covers the head commit. After each push, re-add review labels and re-request review from every expected bot that does not review new commits on its own.

- **Conflicts:** Fetch the base branch and rebase onto it, then push with `--force-with-lease`. Merge the base branch instead if the repository forbids force pushes or someone else has pushed to the branch. Resolve each conflict so both sides' intent survives, and rerun the affected tests before pushing.
- **Failing checks:** Read the failure with `gh run view {run-id} --log-failed`, or open the check's URL for checks outside GitHub Actions. Reproduce it locally when practical and fix the cause. Never skip, disable, or weaken a test or check to make it pass. If the failure is unrelated to the PR, such as a flaky test or broken infrastructure, rerun it once with `gh run rerun {run-id} --failed`.
- **Bot findings:** Read every unresolved bot thread in the report and the latest review body from each bot, since some bots put findings in the review body instead of threads. Fix each valid finding. Decline a finding only when it is wrong or outside the PR's scope, and say why in a reply. A thread GitHub marks outdated still counts: check whether a later commit fixed it, and if so, reply with that commit and resolve the thread. After fixing or replying, resolve the thread:

  ```sh
  gh api graphql -f query='mutation($id: ID!, $body: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $id, body: $body}) { comment { url } } }' -f id={thread-id} -f body='{reply}'
  gh api graphql -f query='mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { isResolved } } }' -f id={thread-id}
  ```

### Hand the PR back

Stop, leave the PR a draft, and report what remains only when:

- A fix needs a decision from the user, such as a change in scope, product behavior, or a public interface.
- A failure unrelated to the PR persists after one rerun.
- The same blocker survives three fix attempts.
- The same head commit has been waiting for 2 hours, or a review cannot run on a draft the user asked you to keep (see [Drafts](#find-the-review-bots)).
- The PR changes UI and you could not capture or upload its screenshots. Say why, list the saved image paths in the final answer, and ask the user to drag them into the description.

## Push checks

Run both checks before the first commit and before every push.

- **Commit email.** GitHub rejects a push (`GH007`) when its commits carry an email address the account keeps private. If `gh api user --jq .email` prints nothing, the address is private, so commit with the account's noreply address, which `gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"'` prints. When `git config user.email` differs, set it for this repository with `git config user.email {noreply-address}`, and rewrite any commit you have not pushed yet so its author and committer both use it. A one-command override such as `git -c user.email=… commit` is not enough, because a later rebase or amend records the configured address as the committer.
- **The user's name and home paths.** Never put the user's own name or an absolute home path, such as `/Users/{name}/` or `/home/{name}/`, in a commit message, PR title, PR description, or comment. Write paths relative to the repository instead. Take the name from the user's instructions or `git config user.name`. Before pushing, search the commit messages, the added lines, and the saved description:

  ```sh
  { git log --format=%B origin/{base}..HEAD; git diff origin/{base}...HEAD | grep '^+'; cat {output-path} 2>/dev/null; } | grep -inE "\b($(git config user.name | tr ' ' '|'))\b|/Users/|/home/"
  ```

  Rewrite each hit. Keep one in the code only when the change needs it, such as a `CODEOWNERS` entry, and say so in the final answer. Check the PR title and each reply to a bot thread the same way before you post it.
