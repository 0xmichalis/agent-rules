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

Verify registration and reread the PR. Route feedback to the registered
session even if idle, busy or unreachable. A timeout or failed delivery
never transfers ownership. If registration fails or the helper is missing,
check for an existing owner or listener first.

## Wait for feedback

Only listen for an unregistered PR without a watch. Outside a branch
checkout, pass its exact URL to `--resource`. In Claude Code use
`run_in_background`. In Codex wait within the turn.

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

* Read live state on every attach and reconnect. GitHub skips earlier events.
  Your own work can trigger events. Inline comments and replies arrive as
  `review.submitted`. Suites finish separately. Check the head with `gh pr checks`.
* On the first event or timeout (exit 8), reread, act and listen again while
  open and unregistered. Never poll. On closure or merge, stop and follow
  [Git cleanup](../../rules/git.md#cleanup) for your PRs.
* If the github.com preview is missing or denied, read the PR and report
  the monitoring gap before handoff.

## Write

* Reply inline with `gh api` using POST on the PR's `comments` endpoint.
  Pass `-f body="$reply"` and `-F in_reply_to="$parent_id"` with the numeric
  parent comment ID. The repo-level `pulls/comments/ID/replies` path returns 404.
* If `gh pr edit` lacks `read:project` scope, PATCH the PR directly with
  `gh api -X PATCH` and only the changed `-f body` or `-f title` fields.
