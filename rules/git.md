# Git and pull requests

## Prepare

* Check open PRs first. Build on existing work where possible. Fetch the
  intended base and use a fresh feature branch and worktree for changes.
  Read-only reviews need no checkout change. Never move or delete a branch
  held by another worktree.
* Stage files explicitly. Review every commit from merge base to head before
  opening or updating a PR. Keep each change with its tests. Fold corrections,
  renames and removals into the commit that introduced them in this PR.
  Drop empty or superseded commits. Check each step and the final tree.
* Preserve authorship, signing and others' commits. Omit AI attribution
  unless required. Never mention private repos in public work. Cite
  published commit permalinks for code evidence.

## Publish

* Avoid direct pushes to protected branches. Honor local-only requests.
  Publish unrelated work only as instructed.
* Publish verified in-scope fixes to my open PRs without further approval,
  including folding corrections into published commits. Verify I own both
  PR and branch. Require a writable, unprotected, non-default, unshared
  source branch with no unpublished work at risk.
* Other rewrites of published history require authorization. Rewrite a
  remote branch only if I own it. Recheck its tip immediately before pushing.
  Pin `--force-with-lease` to that branch's original full remote SHA. Stop on
  a changed tip or rejected push. Never refresh the lease or force unconditionally.
* When pushing a rebased PR to my fork, also fast-forward its `main` to
  upstream `main`. Push atomically when supported and verify both remote tips.
  Never force `main`. Preserve and report fork-only commits.
* After an owned PR update, fast-forward a matching user checkout
  when safe. Stop on divergence. Never reset or stash user work to sync.

## Review and follow up

* Use [github-cli](../skills/github-cli/SKILL.md) for registration and watches.
  The registered session owns follow-up even when idle, busy or unreachable.
  Fresh workers may help. Take over only unowned PRs or after confirming
  the owner session closed and released the PR.
* Review the live head. Check other readers of changed data and APIs,
  persisted state, rollback, pinned dependencies, deploy order, alerts and
  whether tests can fail. Support findings with code, reproduction or live
  evidence. Check CI before approval and respect self-review restrictions.
* Post requested reviews inline, including non-blocking notes. Choose
  COMMENT, APPROVE or REQUEST_CHANGES from verified findings. Leave approval
  summaries empty by default. The author resolves threads.
* On your PRs, reply with evidence in every thread before resolving,
  including automated and declined findings. Reply without asking. Avoid
  duplicates and skip quota and rate-limit notices.
* While working, keep one bounded `gh event listen` per open PR you own,
  including registered PRs. Reuse a matching listener. Check live state
  on attach, reconnect, event, timeout and before yielding. Handle missed
  feedback, CI failures and conflicts. Check work done or underway first.
* Watch owned and reviewed PRs through merge or closure. Reuse existing
  watches. Report gaps at handoff if no watch continues while idle.
  Changes just before idle can be missed, so recheck on resume. Never poll.
* A review assignment is separate from PR ownership. Re-review each push
  or reply. Check CI and reviews before handoff. Wait for automated reviews
  of the current head before merging.

## Cleanup

* Remove your clean worktrees once work and feedback are handled. Preserve
  open PR heads and bases. On confirmed merge or closure, stop watching.
  Delete the local PR branch only when no checkout holds it and no unique
  work is at risk. Report blockers.
* When one of my PRs merges or closes, you have standing permission to
  delete my remote source feature branch, forks included. Check the actual
  ref even with auto-delete. Skip absent, protected, shared, checked-out,
  reused, base and default branches.
* Immediately before deletion, reconfirm closure, ownership, source repo and
  ref. Require the source tip to match the PR's final head SHA and verify
  recovery from an independent ref such as GitHub's PR head. Delete only
  the source ref with `--force-with-lease` pinned to that SHA. Verify absence.
  Stop and report uncertainty or rejection without refreshing the lease.
