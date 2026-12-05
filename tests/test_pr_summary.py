import contextlib
import importlib.util
import io
import subprocess
import time
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/github-cli/scripts/pr_summary.py"
SPEC = importlib.util.spec_from_file_location("pr_summary", SCRIPT)
summary = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(summary)
REPO = "https://github.com/fixture/repo"
PR = REPO + "/pull/1"
HEAD = "a" * 40


def page(nodes, total=None, cursor=None):
    return {
        "nodes": nodes,
        "totalCount": len(nodes) if total is None else total,
        "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
    }


def response(checks=None, threads=None, head=HEAD):
    return {
        "headRefOid": head,
        "commits": {"nodes": [{"commit": {
            "oid": head, "statusCheckRollup": None if checks is None else {"contexts": checks},
        }}]},
        "reviewThreads": page([]) if threads is None else threads,
    }


def review(number, resolved=False, outdated=False):
    return {"isResolved": resolved, "isOutdated": outdated, "path": "app.py",
            "comments": {"nodes": [{"url": f"{PR}#discussion_r{number}"}]}}


class SummaryTests(unittest.TestCase):
    def test_gathers_current_head_and_paginates_connections_independently(self):
        checks = page([
            {"__typename": "CheckRun", "name": "build", "status": "COMPLETED",
             "conclusion": "FAILURE", "url": REPO + "/runs/456"},
            {"__typename": "StatusContext", "context": "deploy", "state": "PENDING"},
        ])
        def fetch(check_state, thread_state):
            if thread_state.cursors:
                self.assertFalse(check_state.more)
                self.assertEqual(thread_state.cursors, ["next"])
                return {"headRefOid": HEAD, "reviewThreads": page([review(2, outdated=True)], 2)}
            return response(checks, page([review(1, resolved=True)], 2, "next"))

        found = summary.summarize(fetch, REPO, PR)
        self.assertEqual(found["head_sha"], HEAD)
        self.assertEqual(found["checks"]["pending"], 1)
        self.assertEqual(found["checks"]["failed"], [{"name": "build", "state": "FAILURE", "url": REPO + "/runs/456"}])
        self.assertEqual(found["review_threads"]["open"], [{"path": "app.py", "outdated": True, "url": PR + "#discussion_r2"}])
        self.assertTrue(found["review_threads"]["complete"])

    def test_no_check_rollup_and_incomplete_thread_scan_are_distinct(self):
        scanned = summary.MAX_REQUESTS

        def fetch(check_state, thread_state):
            current = len(thread_state.cursors) + 1
            return response(threads=page([review(current)], scanned + 1, str(current)))

        found = summary.summarize(fetch, REPO, PR)
        self.assertTrue(found["checks"]["complete"])
        self.assertEqual(found["checks"]["total"], 0)
        self.assertFalse(found["review_threads"]["complete"])
        self.assertEqual(found["review_threads"]["scanned"], scanned)

    def test_links_are_capped_even_when_the_scan_finishes(self):
        count = summary.MAX_LINKS + 1
        found = summary.summarize(lambda *_: response(threads=page([review(n) for n in range(count)])), REPO, PR)
        self.assertTrue(found["review_threads"]["complete"])
        self.assertEqual(found["review_threads"]["open_count"], count)
        self.assertEqual(len(found["review_threads"]["open"]), summary.MAX_LINKS)

    def test_repeated_cursor_and_new_head_fail(self):
        first = response(threads=page([review(1)], 3, "repeat"))
        for second, reason in ((first, "did not advance"), (response(head="b" * 40), "head changed")):
            with self.subTest(reason=reason), self.assertRaisesRegex(summary.SummaryError, reason):
                results = iter([first, second])
                summary.summarize(lambda *_: next(results), REPO, PR)

    def test_cli_does_not_echo_urls_or_provider_errors_containing_credentials(self):
        sentinel = "SENTINEL_CREDENTIAL"
        bad = PR + "?token=" + sentinel
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit):
            summary.main([bad])
        self.assertNotIn(sentinel, stderr.getvalue())
        script = subprocess.CompletedProcess([], 1, stdout=b"", stderr=bad.encode())
        with patch.object(summary.subprocess, "run", return_value=script):
            with self.assertRaises(summary.SummaryError) as failure:
                summary.request("fixture", "repo", "1", summary.Connection(), summary.Connection(), time.monotonic() + 1)
        self.assertNotIn(sentinel, str(failure.exception))
        check = {"__typename": "CheckRun", "name": "CI", "status": "COMPLETED", "conclusion": "FAILURE",
                 "url": REPO + f"/runs/2?token={sentinel}"}
        self.assertEqual(summary.check_item(check, REPO, PR)[0]["url"], PR + "/checks")
