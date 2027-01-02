---
name: github-cli
description: Use gh for GitHub issues and PRs, including comments, registration, inline replies, edits and event-driven follow-up.
---

# GitHub CLI

## Read

Use `gh` for GitHub links unavailable via search. Always read issue comments
with `gh issue view` and `--comments`. From the PR branch, read the live head,
review decision and checks together.

```bash
gh pr view --json url,headRefOid,reviewDecision,statusCheckRollup \
  --jq '{url, headRefOid, reviewDecision, checks: [
    .statusCheckRollup[] | {
      name: (.name // .context),
      state: ((.conclusion | select(length > 0)) // .status // .state)
    }
  ]}'
```

Use `gh api --paginate` for lists and `--jq` to select fields. Under
`repos/{owner}/{repo}/pulls/NUMBER`, read `reviews` for submissions,
`reviews/REVIEW_ID/comments` for one review and `comments` for all inline
comments. Supply the numeric IDs. `gh` fills the owner and repo from the checkout.

## Register

Immediately after opening, confirm `gh pr view` selects the new PR. From
the creating session on its branch, register if the helper is installed.

```bash
"$HOME/.local/bin/pr-owner" register "$(gh pr view --json url --jq .url)"
```

Verify that the exact URL maps to your session, then reread the PR.

```bash
"$HOME/.local/bin/pr-owner" list
```

A timeout or failed delivery never transfers ownership.
If registration fails or the helper is missing, check for an existing owner
and watch first. Use the listener below for your unregistered PRs. Never
take over another owner's PR. For a separate review assignment, reuse its
watch or listen for review updates without changing ownership.

The five-minute monitor keeps tracking and checks the registered session
before delivery. While that session is working, the monitor skips dispatch
without queuing or replaying those changes. Once idle, the session receives
new meaningful updates. If activity is unknown, the monitor preserves
pending work and verifies activity before sending.

## Wait for feedback

While working, run one bounded `gh event listen` per open PR you own,
even after registration. Reuse a matching listener. Use the PR branch
checkout or pass the exact PR URL to `--resource`. In Claude Code use
`run_in_background`. In Codex keep the command within the turn.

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

* Read live state on every attach, reconnect and notification. GitHub skips
  earlier events and can deliver duplicates. Check the head, reviews,
  conversation comments, inline threads and replies, CI, conflicts and PR
  state. Suites finish separately. Use `gh pr checks` for the full result.
* The command exits on the first event or timeout (exit 8). In either case,
  reread the PR, handle missed updates and rearm as needed while working
  and the PR is open. Never poll, detach a daemon or extend a turn just to
  keep listening.
* Before yielding, confirm what will watch each owned or reviewed PR while
  idle. Report gaps at handoff if no watch survives or the github.com
  preview is unavailable. Stop the listener and make one final live check.
  Changes the monitor sees between that check and idle can go unseen until
  the next event or live check. Reconcile again on resume.
* On confirmed closure or merge, stop listening and follow
  [Git cleanup](../../rules/git.md#cleanup) for your PRs.

## Write

* Reply inline with `gh api` using POST on the PR's `comments` endpoint.
  Pass `-f body="$reply"` and `-F in_reply_to="$parent_id"` with the numeric
  parent comment ID. The repo-level `pulls/comments/ID/replies` path returns 404.
* If `gh pr edit` lacks `read:project` scope, PATCH the PR directly with
  `gh api -X PATCH` and only the changed `-f body` or `-f title` fields.
