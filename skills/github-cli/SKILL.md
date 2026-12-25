---
name: github-cli
description: Driving GitHub through the gh CLI — reading issues with comments, fetching PR reviews and inline review comments, replying inline via in_reply_to, waiting for PR feedback with gh event listen, and the REST workaround for gh pr edit's missing OAuth scope. Load when reading, responding to or waiting on GitHub issues and pull requests.
---

# GitHub Guidelines

Working with GitHub through the `gh` CLI. These are the endpoints and
workarounds that aren't discoverable from `gh --help`.

`gh` expands `{owner}` and `{repo}` from the current directory. Everything
in angle brackets is a placeholder you substitute before running.

## Reading

* From a checkout on the PR branch, fetch its head, review decision and
  check states in one call. Use the paginated reads below for review comments.

  ```bash
  gh pr view --json url,headRefOid,reviewDecision,statusCheckRollup \
    --jq '{url, headRefOid, reviewDecision, checks: [
      .statusCheckRollup[] | {
        name: (.name // .context),
        state: ((.conclusion | select(length > 0)) // .status // .state)
      }
    ]}'
  ```

* When a GitHub link isn't reachable by web search, fetch it with `gh`.
* `gh issue view <id> --comments` — always read the comments, not just the
  issue body.
* Reviews on a PR:
  `gh api --paginate repos/{owner}/{repo}/pulls/<pr>/reviews`
* Comments within one review:
  `gh api --paginate repos/{owner}/{repo}/pulls/<pr>/reviews/<review_id>/comments`
* All inline review comments on a PR:
  `gh api --paginate repos/{owner}/{repo}/pulls/<pr>/comments`

List endpoints return 30 items per page; without `--paginate` a busy PR
silently loses comments.

Pipe through `jq` to keep the output small:

```bash
gh api --paginate repos/{owner}/{repo}/pulls/<pr>/reviews | jq '.[].id, .[].user.login'
gh api --paginate repos/{owner}/{repo}/pulls/<pr>/comments | jq '.[].id, .[].body'
```

## Waiting for PR feedback

After pushing or posting, wait for the next comment, review, push, merge or
close instead of polling:

```bash
gh event listen --timeout 90m \
  --resource https://github.com/<owner>/<repo>/pull/<pr> \
  --event com.github.pull_request.comment.created.v1,com.github.pull_request.review.submitted.v1,com.github.pull_request.head.changed.v1,com.github.pull_request.state.changed.v1
```

* Start it after your own pushes and replies, which also trigger it. Once it
  prints `Listening for events.`, read the PR: earlier activity is not replayed.
* It exits on the first event. Read the PR, handle what is new, then start it
  again. Stop when the PR merges or closes.
* Exit status 8 is the timeout. Read the PR, then restart if you are reviewing
  it; on your own PR, report its state and stop.
* Inline comments and thread replies arrive as `review.submitted`.
* CI results do not trigger it. Read `gh pr checks <pr>` too, or add
  `com.github.pull_request.check_suite.status.changed.v1`, which fires once per
  check suite.
* In Claude Code, run it with `run_in_background`; its exit wakes the session.
  Codex does not wake after its turn ends, so wait on the running command
  within the turn.
* `gh event` is a github.com preview for enabled accounts. If it is missing or
  refused, read the PR before handoff instead.

## Writing

Reply to a review comment inline by POSTing with `in_reply_to` set to the
parent comment ID:

```bash
gh api repos/{owner}/{repo}/pulls/<pr>/comments \
  -X POST -f body="reply text" -F in_reply_to=<comment_id>
```

`/pulls/comments/<id>/replies` does **not** exist and returns 404.

`gh pr edit` needs the `read:project` OAuth scope, which often isn't
granted. Patch the PR directly instead:

```bash
gh api repos/{owner}/{repo}/pulls/<pr> -X PATCH \
  -f body="..." -f title="..."
```
