---
name: github-cli
description: Driving GitHub through the gh CLI — registering ownership of new PRs, reading issues with comments, fetching PR reviews and inline review comments, replying inline via in_reply_to, waiting for PR feedback with gh event listen, and the REST workaround for gh pr edit's missing OAuth scope. Load when opening, reading, responding to or waiting on GitHub issues and pull requests.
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

## Registering a new PR

If the helper is installed, register immediately after opening a PR. Use
the creating session and the PR branch checkout. Confirm `gh pr view`
selects the PR you just opened.

```bash
"$HOME/.local/bin/pr-owner" register "$(gh pr view --json url --jq .url)"
```

Confirm registration succeeded and read the current PR for any changes
during setup. Use the existing watch for registered PRs. Route subsequent
feedback to the registered session even when it is idle or busy. Never start
a second listener or take over because of a timeout or failed delivery.
If the helper is absent or registration fails, check for an existing owner
or listener before using the fallback below.

## Waiting for PR feedback

For an unregistered PR without an existing watch, use this fallback from
the PR branch checkout. When reviewing without a checkout, pass the exact
PR URL to `--resource`.

```bash
gh event listen --timeout 90m \
  --resource "$(gh pr view --json url --jq .url)" \
  --event com.github.pull_request.comment.created.v1 \
  --event com.github.pull_request.review.submitted.v1 \
  --event com.github.pull_request.head.changed.v1 \
  --event com.github.pull_request.state.changed.v1 \
  --event com.github.pull_request.merge_conflict.v1 \
  --event com.github.pull_request.check_suite.status.changed.v1
```

* Read the PR after every attachment or reconnect. GitHub does not replay
  earlier activity. Your own pushes and replies can also trigger events.
* The command exits on the first event or with status 8 on timeout. In both
  cases read the live PR, handle outstanding work and restart the listener
  while the PR remains open and unregistered. Never poll. Stop on confirmed
  merge or closure and follow the Git cleanup rules for your own PRs.
* Inline comments and thread replies arrive as `review.submitted`.
* Each completed check suite can emit its own event. Read `gh pr checks` on
  the PR branch to see the full result for the current head.
* In Claude Code, use `run_in_background` so listener exit wakes the session.
  In Codex, wait on the fallback command within the turn.
* `gh event` is a github.com preview for enabled accounts. If it is missing or
  refused, read the PR and report the monitoring gap before handoff.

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
