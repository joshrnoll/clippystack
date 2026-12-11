import unittest

from pr_readiness import readiness

HEAD, OLD = "head", "old"
BOT = {"__typename": "Bot", "login": "cubic-dev-ai"}
PASSED_CHECK = {"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "conclusion": "SUCCESS", "detailsUrl": ""}


def review(commit, state="COMMENTED", body="**No issues found**", author=BOT):
    return {"author": author, "state": state, "body": body, "submittedAt": "", "url": "", "commit": {"oid": commit}}


def payload(checks=(PASSED_CHECK,), reviews=(), threads=(), repo_has_ci=True, merged_prs=True, workflows=False):
    rollup = {"contexts": {"nodes": list(checks)}} if checks else None
    merged_rollup = {"state": "SUCCESS"} if repo_has_ci else None
    merged = [{"commits": {"nodes": [{"commit": {"statusCheckRollup": merged_rollup}}]}}] if merged_prs else []
    return {"data": {"repository": {
        "workflows": {"__typename": "Tree"} if workflows else None,
        "pullRequests": {"nodes": merged},
        "pullRequest": {
            "number": 1, "url": "", "isDraft": True, "state": "OPEN", "mergeable": "MERGEABLE",
            "mergeStateStatus": "CLEAN", "headRefOid": HEAD, "baseRefName": "main",
            "commits": {"nodes": [{"commit": {"statusCheckRollup": rollup}}]},
            "reviews": {"nodes": list(reviews)},
            "reviewThreads": {"nodes": list(threads)},
        },
    }}}


class ReadinessTest(unittest.TestCase):
    def test_review_of_head_with_passing_checks_is_ready(self):
        self.assertEqual(readiness(payload(reviews=[review(HEAD)]), ["cubic-dev-ai[bot]"])["status"], "ready")

    def test_no_checks_waits_when_repo_has_ci(self):
        result = readiness(payload(checks=()), [])
        self.assertEqual(result["status"], "waiting")
        self.assertIn("no checks on the head commit yet", result["waiting"])

    def test_no_checks_is_ready_when_repo_has_no_ci(self):
        self.assertEqual(readiness(payload(checks=(), repo_has_ci=False), [])["status"], "ready")

    def test_no_checks_in_new_repo_waits_when_pr_has_workflows(self):
        self.assertEqual(readiness(payload(checks=(), merged_prs=False, workflows=True), [])["status"], "waiting")

    def test_no_checks_in_new_repo_is_ready_without_workflows(self):
        self.assertEqual(readiness(payload(checks=(), merged_prs=False), [])["status"], "ready")

    def test_review_of_older_commit_waits(self):
        result = readiness(payload(reviews=[review(OLD)]), ["cubic-dev-ai"])
        self.assertEqual(result["status"], "waiting")
        self.assertIn("no review of the head commit from cubic-dev-ai", result["waiting"])

    def test_thread_reply_does_not_count_as_review(self):
        reviews = [review(OLD, state="CHANGES_REQUESTED"), review(HEAD, body="")]
        result = readiness(payload(reviews=reviews), ["cubic-dev-ai"])
        self.assertEqual(result["status"], "blocked")
        self.assertIn("cubic-dev-ai requested changes", result["blocked"])
        self.assertIn("no review of the head commit from cubic-dev-ai", result["waiting"])

    def test_outdated_unresolved_bot_thread_blocks(self):
        thread = {
            "id": "T1", "isResolved": False, "isOutdated": True, "path": "a.py", "line": None,
            "comments": {"nodes": [{"author": BOT, "body": "bug", "url": ""}]},
        }
        result = readiness(payload(reviews=[review(HEAD)], threads=[thread]), ["cubic-dev-ai"])
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(result["unresolvedBotThreads"][0]["outdated"])


if __name__ == "__main__":
    unittest.main()
