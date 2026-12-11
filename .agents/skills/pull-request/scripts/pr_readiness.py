#!/usr/bin/env python3
"""Report whether a pull request is ready to open for human review.

Usage: pr_readiness.py [PR] [--repo OWNER/NAME] [--bot LOGIN ...] [--watch SECONDS]

Ready means the PR is mergeable without conflicts, every CI check on the head
commit passed, and every bot review passed: each --bot LOGIN has reviewed the
head commit, no bot's latest review requests changes, and no bot review thread
is unresolved. A head commit with no checks is still waiting, unless none of
the last 10 merged PRs had checks either, or, in a repository with no merged
PRs, the PR has no .github/workflows. PR defaults to the current branch's PR.

Prints a JSON report. Exit codes:
  0  ready
  1  blocked: the agent must act (conflicts, failing checks, bot findings)
  2  waiting: something is still running (checks, mergeability, a bot review)
  3  error: the PR could not be read

--watch polls every 30 seconds while the result is "waiting", for at most
SECONDS, then prints the last report.
"""
import argparse
import json
import subprocess
import sys
import time

QUERY = """
query($owner: String!, $name: String!, $number: Int!, $workflows: String!) {
  repository(owner: $owner, name: $name) {
    workflows: object(expression: $workflows) { __typename }
    pullRequests(states: MERGED, last: 10) { nodes {
      commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }
    } }
    pullRequest(number: $number) {
      number url isDraft state mergeable mergeStateStatus headRefOid baseRefName
      commits(last: 1) { nodes { commit { statusCheckRollup { contexts(first: 100) { nodes {
        __typename
        ... on CheckRun { name status conclusion detailsUrl }
        ... on StatusContext { context state targetUrl }
      } } } } } }
      reviews(last: 100) { nodes {
        author { __typename login } state body submittedAt url commit { oid }
      } }
      reviewThreads(first: 100) { nodes {
        id isResolved isOutdated path line
        comments(first: 1) { nodes { author { __typename login } body url } }
      } }
    }
  }
}
"""

PASSED = {"SUCCESS", "NEUTRAL", "SKIPPED"}
PENDING_STATES = {"PENDING", "EXPECTED"}


def gh(*args):
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"gh {' '.join(args)} failed")
    return result.stdout


def resolve_pr(pr, repo):
    args = ["pr", "view", "--json", "number,url"]
    if pr:
        args.insert(2, pr)
    if repo:
        args += ["--repo", repo]
    data = json.loads(gh(*args))
    owner, name = data["url"].split("github.com/", 1)[1].split("/")[:2]
    return owner, name, data["number"]


def is_bot(author):
    return bool(author) and (author.get("__typename") == "Bot" or author["login"].endswith("[bot]"))


def bot_login(author):
    return author["login"].removesuffix("[bot]")


def head_rollup(pr):
    commits = pr["commits"]["nodes"]
    return commits[0]["commit"]["statusCheckRollup"] if commits else None


def classify_check(node):
    if node["__typename"] == "CheckRun":
        name, url = node["name"], node["detailsUrl"]
        if node["status"] != "COMPLETED":
            return name, url, "pending"
        return name, url, "passed" if node["conclusion"] in PASSED else "failed"
    name, url, state = node["context"], node["targetUrl"], node["state"]
    if state in PENDING_STATES:
        return name, url, "pending"
    return name, url, "passed" if state == "SUCCESS" else "failed"


def report(owner, name, number, expected_bots):
    return readiness(json.loads(gh(
        "api", "graphql", "-f", f"query={QUERY}",
        "-F", f"owner={owner}", "-F", f"name={name}", "-F", f"number={number}",
        "-f", f"workflows=refs/pull/{number}/head:.github/workflows",
    )), expected_bots)


def readiness(data, expected_bots):
    repo = data["data"]["repository"]
    pr = repo["pullRequest"]
    blocked, waiting = [], []

    if pr["state"] != "OPEN":
        blocked.append(f"PR is {pr['state'].lower()}")
    if pr["mergeable"] == "CONFLICTING":
        blocked.append(f"conflicts with {pr['baseRefName']}")
    elif pr["mergeable"] == "UNKNOWN":
        waiting.append("GitHub is still computing mergeability")

    checks = {"passed": [], "pending": [], "failed": []}
    for node in (head_rollup(pr) or {}).get("contexts", {}).get("nodes", []):
        check_name, url, status = classify_check(node)
        checks[status].append({"name": check_name, "url": url})
    if checks["failed"]:
        blocked.append(f"{len(checks['failed'])} failing check(s)")
    if checks["pending"]:
        waiting.append(f"{len(checks['pending'])} pending check(s)")
    merged = repo["pullRequests"]["nodes"]
    has_ci = any(head_rollup(m) for m in merged) if merged else repo["workflows"] is not None
    if not any(checks.values()) and has_ci:
        waiting.append("no checks on the head commit yet")

    latest = {}
    for review in pr["reviews"]["nodes"]:
        # A bot's reply in a review thread is an empty COMMENTED review, not a review of the commit.
        if review["state"] == "COMMENTED" and not review["body"]:
            continue
        if is_bot(review["author"]) and review["state"] != "PENDING":
            latest[bot_login(review["author"])] = review
    bots = {
        login: {
            "state": review["state"],
            "submittedAt": review["submittedAt"],
            "url": review["url"],
            "onHead": (review["commit"] or {}).get("oid") == pr["headRefOid"],
        }
        for login, review in latest.items()
    }
    for login, review in bots.items():
        if review["state"] == "CHANGES_REQUESTED":
            blocked.append(f"{login} requested changes")
    missing = [b.removesuffix("[bot]") for b in expected_bots if not bots.get(b.removesuffix("[bot]"), {}).get("onHead")]
    if missing:
        waiting.append(f"no review of the head commit from {', '.join(missing)}")

    threads = []
    for thread in pr["reviewThreads"]["nodes"]:
        first = (thread["comments"]["nodes"] or [None])[0]
        if thread["isResolved"] or not first or not is_bot(first["author"]):
            continue
        threads.append({
            "id": thread["id"],
            "bot": bot_login(first["author"]),
            "path": thread["path"],
            "line": thread["line"],
            "outdated": thread["isOutdated"],
            "url": first["url"],
            "body": first["body"][:500],
        })
    if threads:
        blocked.append(f"{len(threads)} unresolved bot thread(s)")

    status = "blocked" if blocked else "waiting" if waiting else "ready"
    return {
        "status": status,
        "pr": {k: pr[k] for k in ("number", "url", "isDraft", "mergeable", "mergeStateStatus", "headRefOid")},
        "blocked": blocked,
        "waiting": waiting,
        "checks": {"failed": checks["failed"], "pending": checks["pending"], "passed": len(checks["passed"])},
        "botReviews": bots,
        "unresolvedBotThreads": threads,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pr", nargs="?")
    parser.add_argument("--repo")
    parser.add_argument("--bot", action="append", default=[], help="bot login whose review is required")
    parser.add_argument("--watch", type=int, default=0, metavar="SECONDS")
    args = parser.parse_args()

    try:
        owner, name, number = resolve_pr(args.pr, args.repo)
        deadline = time.monotonic() + args.watch
        result = report(owner, name, number, args.bot)
        while result["status"] == "waiting" and time.monotonic() < deadline:
            time.sleep(min(30, max(1, deadline - time.monotonic())))
            result = report(owner, name, number, args.bot)
    except (RuntimeError, KeyError, TypeError, ValueError) as error:
        print(json.dumps({"status": "error", "error": str(error)}))
        return 3

    print(json.dumps(result, indent=2))
    return {"ready": 0, "blocked": 1, "waiting": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
