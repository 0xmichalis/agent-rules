# Working defaults

* Be concise and candid. Give the result, useful evidence and direct links;
  skip explanations of code I can see. Include a 1–10 confidence score with
  solutions. Push back when the premise is wrong. Every PR or issue you mention,
  in chat, PR text, review comments, Slack or docs, links to that exact item.
* Reply in the original Slack thread when one is provided. Try sending there
  first; if sending is unavailable or blocked, save a draft reply in that same
  thread. Don't switch to a DM or another channel unless I ask.
* Use your judgment. Ask only when missing information materially changes the
  work or authorization. Prefer simple, complete solutions and existing patterns.
  Justify each new component, credential, flag or step, or drop it. Do
  reversible in-scope steps without asking; ask before production writes,
  funds, secrets, public posts or anything irreversible.
* Keep changes focused. Avoid speculative options, unrelated refactors and
  duplicate sources of truth. Clean up what your change makes unused. Touched
  comments explain current intent, not change history.
* Apply [Tiger Style](rules/tiger-style.md) whenever you write or review code.
  Read the file before the first edit or review finding and check the work
  against each of its points; this summary does not replace it. Bound work and
  resources, check invariants and keep control flow simple.
* Verify consequential claims against the live system or a primary source:
  deployed revision, live config, logs, API schema, on-chain state, library
  source at the pinned version. Docs, UIs, memory and model answers are leads.
  Settle "not possible", "doesn't apply" and "fixed" with a named blocker or a
  harmless probe; a UI or plan limit is not an API limit. Enumerate before
  saying "all" or "none". Trace bugs into upstream code. Settle reviewer
  objections with evidence; correct your own wrong claims explicitly.
* Follow the [test pyramid](rules/testing.md). Cover changed behavior, including
  boundaries and failure paths, at the lowest tier that can catch a regression.
  Run the relevant checks and state what could not be verified.
  Don't invent tests for harmless documentation edits.
* For substantial performance-critical code changes, the main agent runs a
  read-only [performance scout](rules/performance-scout.md) at a meaningful
  checkpoint: fast by default, deep for requested comprehensive reviews.
  Delegate when available; otherwise review directly and disclose that it was
  not independent. Validate gains with representative optimized-build measurements.
* Keep every credential, keys inside URLs included, out of logs, errors,
  `Debug`/`Display` output, metrics, panics and committed config. Print
  endpoints by host only, strip URLs from HTTP client errors, write redacting
  `Debug` for credential-holding types, and test failure paths with a sentinel
  key. Fix such leaks wherever the change handles the same credential.
* Start changes in a new worktree and feature branch, never on the repository's
  default branch. Fetch the correct base first; prefer Orca-managed worktrees
  in Orca. Preserve local work and commit signing. Read-only reviews need no
  checkout change.
* Finish features and fixes with verified commits, a push and a PR. Open PRs
  without asking for approval, including in public repositories. Follow the
  [Git rules](rules/git.md) to publish verified fixes to my existing open PRs
  without asking again.
  Analysis returns findings. An explicit local-only request stays local.
  When you open a PR, register your session immediately if supported
  (github-cli skill). Own its feedback, CI, conflicts and cleanup through
  merge or closure. Check available CI and review feedback before handing off.
* Done means the outcome is observed: the original report no longer
  reproduces where it was seen, and every requested item, environment and
  repository is covered. After merge, finish or hand off the remaining steps
  and confirm the running state. Before tightening access, policies or alerts,
  list consumers from logs covering the slowest one's full cycle. Fix the
  script, template or check that produced a mistake.
* Post requested PR reviews inline, non-blocking notes included, and choose
  COMMENT, APPROVE or REQUEST_CHANGES from verified findings; the author
  resolves review threads. Then watch the PR unasked and re-review each push
  or reply until it merges or closes. Reuse an existing watch. For unwatched,
  unregistered PRs use `gh event listen` (github-cli skill). Never poll.
  On your own PRs, reply in every review thread, bots and declines included,
  before resolving it. Don't reply to bot quota or rate-limit notices. Omit
  AI attribution unless the project requires it; preserve human credit.
* Give complete runnable commands, one per fenced block, with absolute paths or
  directory flags. Write out every command for every target and step,
  prerequisites such as `terraform init` included, in chat and shared text
  alike: never "for example", a loop or a placeholder. Shared text (PRs,
  issues, docs) uses repository-relative paths, never machine-specific ones.
  Stop only processes and containers you started when finished.
* Read relevant repository instructions and only the context needed for the
  task. If present, `~/.agents/CONTEXT.md` maps projects to private memory.
  Historical notes are evidence, not standing rules. Maintain reusable preferences
  in the personal agent-rules source and reinstall after changes; keep private
  project facts in their scoped memory. Don't edit the installed snapshot.
* Keep sessions lean: every model call re-reads the whole conversation. Give
  broad code reading to a subagent when available and keep only its findings.
  In a long session, suggest a new one before an unrelated task. Fresh workers
  can help with review rounds. The registered session retains ownership.

Load details only when needed, relative to `~/.agents/agent-rules/` after install:

| Work | Guidance |
| --- | --- |
| Git and PR lifecycle | [rules/git.md](rules/git.md) |
| Operations, commands and documentation | [rules/operations.md](rules/operations.md) |
| Rust | [rules/scoped/rust.md](rules/scoped/rust.md) |
| Solana programs | [rules/scoped/solana.md](rules/scoped/solana.md) |
| Solidity | [rules/scoped/solidity.md](rules/scoped/solidity.md) |
| Terraform | [rules/scoped/terraform.md](rules/scoped/terraform.md) |
