"""Summarize the current GitHub PR head, failed checks, and open review threads."""

import argparse
import json
import re
import subprocess
import time
from dataclasses import dataclass, field


PR_URL = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/pull/([1-9][0-9]{0,9})/?")
PAGE_SIZE = 50
MAX_REQUESTS = 10
MAX_SECONDS = 30
MAX_RESPONSE_BYTES = 512 * 1024
MAX_LINKS = 12
MAX_LABEL_CHARS = 160
FAILED = {"ACTION_REQUIRED", "CANCELLED", "ERROR", "FAILURE", "STALE", "STARTUP_FAILURE", "TIMED_OUT"}
QUERY = """
query($owner: String!, $repo: String!, $number: Int!, $size: Int!,
      $wantChecks: Boolean!, $wantThreads: Boolean!, $check: String, $thread: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      headRefOid
      commits(last: 1) @include(if: $wantChecks) {
        nodes { commit { oid statusCheckRollup {
          contexts(first: $size, after: $check) {
            totalCount pageInfo { hasNextPage endCursor }
            nodes {
              __typename
              ... on CheckRun { name status conclusion url }
              ... on StatusContext { context state }
            }
          }
        } } }
      }
      reviewThreads(first: $size, after: $thread) @include(if: $wantThreads) {
        totalCount pageInfo { hasNextPage endCursor }
        nodes { isResolved isOutdated path comments(first: 1) { nodes { url } } }
      }
    }
  }
}
"""


class SummaryError(ValueError):
    pass


@dataclass
class Connection:
    more: bool = True
    total: int = 0
    scanned: int = 0
    count: int = 0
    pending: int = 0
    links: list = field(default_factory=list)
    cursors: list = field(default_factory=list)

    def consume(self, page, select):
        nodes = page["nodes"]
        self.total = page["totalCount"]
        self.scanned += len(nodes)
        self.more = page["pageInfo"]["hasNextPage"]
        if not isinstance(nodes, list) or len(nodes) > PAGE_SIZE or self.scanned > self.total:
            raise SummaryError("GitHub returned an inconsistent page")
        if self.more:
            cursor = page["pageInfo"]["endCursor"]
            if not nodes or not cursor or cursor in self.cursors:
                raise SummaryError("GitHub pagination did not advance")
            self.cursors.append(cursor)
        elif self.scanned != self.total:
            raise SummaryError("GitHub changed the results during pagination")
        for node in nodes:
            link, pending = select(node)
            self.pending += pending
            if link is not None:
                self.count += 1
                if len(self.links) < MAX_LINKS:
                    self.links.append(link)

    def summary(self):
        return {"total": self.total, "scanned": self.scanned, "complete": not self.more}


def check_item(node, repo_url, pr_url):
    if node["__typename"] == "CheckRun":
        pending = node["status"] != "COMPLETED"
        state, name = node["conclusion"], node["name"]
        link = node["url"] or ""
        if not re.fullmatch(re.escape(repo_url) + r"/runs/[0-9]+", link, flags=re.IGNORECASE):
            link = pr_url + "/checks"
    else:
        state, name = node["state"], node["context"]
        pending = state in {"EXPECTED", "PENDING"}
        link = pr_url + "/checks"
    if pending or state not in FAILED:
        return None, pending
    return {"name": name[:MAX_LABEL_CHARS], "state": state, "url": link}, False


def thread_item(node, pr_url):
    if node["isResolved"]:
        return None, False
    comments = node["comments"]["nodes"]
    link = comments[0]["url"] if comments else ""
    if not re.fullmatch(re.escape(pr_url) + r"#discussion_r[0-9]+", link or "", flags=re.IGNORECASE):
        link = pr_url + "/files"
    return {"path": node["path"][:MAX_LABEL_CHARS], "outdated": node["isOutdated"], "url": link}, False


def summarize(fetch, repo_url, pr_url):
    checks, threads = Connection(), Connection()
    head = None
    for _ in range(MAX_REQUESTS):
        data = fetch(checks, threads)
        oid = data["headRefOid"]
        if not re.fullmatch(r"[0-9a-f]{40}", oid) or (head is not None and head != oid):
            raise SummaryError("PR head changed during collection")
        head = oid
        if checks.more:
            commit = data["commits"]["nodes"][0]["commit"]
            if commit["oid"] != head:
                raise SummaryError("GitHub check results do not match the PR head")
            rollup = commit["statusCheckRollup"]
            if rollup is None and not checks.scanned:
                checks.more = False
            else:
                checks.consume(rollup["contexts"], lambda node: check_item(node, repo_url, pr_url))
        if threads.more:
            threads.consume(data["reviewThreads"], lambda node: thread_item(node, pr_url))
        if not checks.more and not threads.more:
            break
    return {
        "url": pr_url,
        "head_sha": head,
        "checks": {**checks.summary(), "pending": checks.pending, "failed_count": checks.count, "failed": checks.links},
        "review_threads": {**threads.summary(), "open_count": threads.count, "open": threads.links},
    }


def request(owner, repo, number, checks, threads, deadline):
    if deadline <= time.monotonic():
        raise SummaryError("GitHub collection timed out")
    command = [
        "gh", "api", "graphql", "--hostname", "github.com", "-f", f"query={QUERY}",
        "-f", f"owner={owner}", "-f", f"repo={repo}", "-F", f"number={number}",
        "-F", f"size={PAGE_SIZE}", "-F", f"wantChecks={str(checks.more).lower()}",
        "-F", f"wantThreads={str(threads.more).lower()}",
    ]
    for name, connection in (("check", checks), ("thread", threads)):
        if connection.more and connection.cursors:
            command.extend(["-f", f"{name}={connection.cursors[-1]}"])
    result = subprocess.run(command, capture_output=True, timeout=deadline - time.monotonic())
    if result.returncode:
        raise SummaryError("GitHub query failed. Check gh authentication and repository access.")
    if len(result.stdout) > MAX_RESPONSE_BYTES:
        raise SummaryError("GitHub response exceeded the byte limit")
    payload = json.loads(result.stdout)
    if payload.get("errors"):
        raise SummaryError("GitHub returned GraphQL errors")
    return payload["data"]["repository"]["pullRequest"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="GitHub.com pull request URL")
    args = parser.parse_args(argv)
    match = PR_URL.fullmatch(args.url)
    if match is None or int(match[2]) > 2_147_483_647:
        parser.error("provide a GitHub.com pull request URL ending in /pull/<number>")
    repository, number = match.groups()
    owner, repo = repository.split("/")
    repo_url = f"https://github.com/{repository}"
    deadline = time.monotonic() + MAX_SECONDS

    def fetch(checks, threads):
        return request(owner, repo, number, checks, threads, deadline)

    try:
        summary = summarize(fetch, repo_url, f"{repo_url}/pull/{number}")
    except SummaryError as error:
        parser.exit(1, f"{error}\n")
    except subprocess.TimeoutExpired:
        parser.exit(1, "GitHub collection timed out\n")
    except OSError:
        parser.exit(1, "Could not run the GitHub CLI\n")
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        parser.exit(1, "GitHub returned an invalid response\n")
    print(json.dumps(summary, separators=(",", ":")))


if __name__ == "__main__":
    main()
