# Git and pull requests

* Start changes in a new worktree and feature branch, never on the repository's
  default branch. Fetch before starting and use the intended PR base. Check
  the target repository's open PRs for the same change first; review or build
  on an existing one rather than opening a duplicate.
* Never move or delete a branch held by another worktree. Stage relevant files
  explicitly, retain signing and avoid direct pushes to protected branches.
* Before opening or updating a PR, review the commits from the merge base to
  the head. Group each logical change with its tests. Fold fixes, renames and
  removals of work introduced in the same PR into the commit that introduced
  it. Drop superseded versions and empty commits. Each commit should stand on
  its own without a later correction.
* Preserve authorship, signing and other people's commits. Verify the final
  tree matches the intended result and run relevant checks at each step.
* For my existing open PRs, publish verified in-scope fixes without further
  approval, including folding corrections into published commits. Verify
  I own the PR and source branch. Check that the branch is writable,
  unprotected, non-default and unshared, with no unpublished work at risk.
  Honor local-only requests. Publish unrelated work only as instructed.
* Other rewrites of published history require authorization. Rewrite a
  remote branch only if I own it. Recheck its tip immediately before pushing.
  Pin `--force-with-lease` to the original full remote SHA for that branch
  only. Stop on a changed tip or rejected push. Never refresh the lease or
  force unconditionally.
* When pushing a rebased PR branch to my fork, also fast-forward the fork's
  `main` to the latest upstream `main`. Push both refs atomically when
  supported and verify both remote tips. Never force the fork's `main`.
  If it has fork-only commits, preserve them and report the divergence.
* Route follow-up to the session that registered the PR, even while busy or
  idle. Fresh workers can assist that session without taking ownership.
  A fallback may handle an unowned PR or take over after confirming that the
  registered session closed and released the PR. A timeout or delivery
  failure leaves ownership intact.
* On each notification, read the live PR and reconcile outstanding work.
  Address new comments, reviews, CI failures and conflicts through closure.
  Check for work in progress or already handled before replying or pushing.
  On confirmed merge or closure, stop watching and complete the applicable
  worktree and branch cleanup below. Report any remaining blocker.
* Review the current PR head, not an assumed matching local checkout. Look
  outside the diff: other readers of changed data and APIs, stored data and
  rollback, library behavior at the pinned version, deploy order, alerts, and
  whether the tests can fail. Back substantive findings with code evidence, a
  focused reproduction or a read of live state. Check relevant CI before
  approving; obey platform self-review restrictions.
* Leave approval summaries empty by default; put non-blocking notes inline and
  leave resolving them to the author. On your own PRs, reply in every review
  thread, including automated reviewers and declined or false findings, with
  the evidence, then resolve it. Never resolve silently or ask before
  replying; avoid duplicate replies. Don't reply to automated reviewers'
  quota or rate-limit notices; they contain no findings.
* Check available review comments and CI before handoff and address actionable
  feedback. Automatic reviewers can post minutes after a push; wait for their
  review of the current head before merging.
* In public repositories, don't mention private repos in commits, code
  comments, PR text or review replies.
* After an owned PR update, fast-forward a matching user checkout only when its
  state permits it; stop on divergence. Never reset or stash the user's work to
  force synchronization.
* Once the task and feedback are handled, remove clean worktrees you created.
  Preserve the head and base of every open PR. Delete a local PR branch after
  closure or merge, with no checkout holding it and no unique work at risk.
* When one of my PRs merges or closes without merging, delete my remote
  source feature branch if it still exists, including on my forks. This is
  standing permission. Check the actual source ref regardless of auto-delete
  settings. An absent branch needs no action. Never delete a base, default,
  protected, shared, checked-out or reused branch.
* Immediately before deletion, confirm the PR is still closed or merged and
  recheck ownership, source repository and ref. Require the tip to match the
  PR's final head SHA and verify that the work remains recoverable from an
  independent ref, such as GitHub's PR head.
  Delete only that source ref with an explicit `--force-with-lease` pinned
  to that SHA. Verify absence. Stop and report uncertainty or a rejected
  lease without refreshing it.
* Use published commit permalinks for precise code evidence. Keep human
  co-authorship; omit AI/model/session attribution unless the target project
  requires disclosure.
