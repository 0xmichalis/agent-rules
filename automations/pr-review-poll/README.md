# PR review poll

Starts an agent review session in Orca when someone mentions you in Slack with a
link to a pull request in your GitHub organization. The poll uses your connected
Slack account.

## How it works

Orca starts the systemd user service every minute. The service runs
`pr_review_poll.py run` and systemd coalesces requests while it is still going.
Each run has three steps.

1. Housekeeping. Every three minutes it checks the pull requests of the sessions
   it started. New commits, new comments from people or a new Slack request are
   sent to the session's agent as a message; a busy agent takes it after its
   current turn. When all of a session's pull requests have merged or closed,
   its tab is closed.
2. Poll. The script checks Codex included usage and searches the connected
   Slack account for mentions of you starting 30 minutes before the last
   successful poll. The overlap allows for Slack search indexing delays.
   GPT-6.1 Terra extracts permalinks, authors and pull request links from the
   results, with command tools and connectors disabled. If Codex is unavailable
   or the poll fails, a restricted Claude Haiku session runs the same search
   with only the Slack search tool allowed. Both paths return structured
   requests and exclude messages already handled. If both polls fail, the
   next run retries from the same cursor.
3. Submit. The dispatcher validates the permalink, author and pull request URLs
   and ignores messages it has handled. It skips pull requests that are merged
   or closed, yours, opened from a fork or approved by you at the current head.
   It starts one agent per message with `orca agent launch`, as a tab named
   `review-<repo>-<number>` in the Orca workspace that contains `REVIEW_CWD`.
   The agent's prompt contains only the validated URLs. At most three agents
   review at once. Queued requests get the first available slots. A failed
   launch stays queued for retry.

New reviews use the Codex subscription default at `max` effort. Orca requires a
model to set effort, so the first review in each run reads the default from
Codex's `model/list`. This follows subscription changes even when you have
selected a different model locally. If Codex cannot identify one default with
`max` support, the requests stay queued for the next run.

When Claude handles the poll, new and queued Codex reviews use Claude Code's
`default` model at `max`. The next successful Codex poll restores the configured
reviewer. If both polls fail, queued Codex and Claude reviews wait for a later
run. The dispatcher tracks terminal tabs and sends updates to the existing
session without changing its model or effort.

Review sessions never approve. When a pull request is ready, the agent sends a
push notification if it can and waits; open its tab in Orca and ask it to
approve.

## Requirements

- Linux with a systemd user manager.
- Orca's local scheduler and an Orca workspace containing `REVIEW_CWD`.
- For the primary poll, `codex` on the service's `PATH` and a ChatGPT account
  with Slack connected to the same workspace and access to GPT-6.1 Terra.
- For fallback, `claude` on the service's `PATH` and Claude Code signed in to
  claude.ai with the Slack connector connected.
- `gh` signed in with access to the organization.

## Set up

If upgrading from the systemd timer, disable it before installing the snapshot:

```bash
systemctl --user disable --now pr-review-poll.timer
```

Install the snapshot from this checkout:

```bash
python3 scripts/install.py
```

Create `~/.config/pr-review-poll/env` with your values:

```sh
SLACK_USER_ID=U0123ABCD
SLACK_DOMAIN=example.slack.com
GITHUB_ORG=ExampleOrg
GITHUB_LOGIN=your-github-login
REVIEW_CWD=/absolute/path/to/your/workspace
ORCA_CLI_COMMAND=/absolute/path/to/orca-cli
```

Set `ORCA_CLI_COMMAND` to the value of `$ORCA_CLI_COMMAND` in an Orca terminal.
Outside Orca's terminals, `orca` on Linux usually starts the GNOME screen
reader, and an older `orca-ide` may not have the agent commands.

`REVIEW_AGENT` and `REVIEW_MODEL` can override the reviewer. Leave both unset
to follow the Codex subscription default. Every review requests `max` effort.
You can remove any old `REVIEW_EFFORT` setting because the poll ignores it.

Replay the last day without starting sessions. It uses separate state and
prints what it would do:

```bash
systemd-run --user --wait --pipe --collect \
  -p EnvironmentFile="$HOME/.config/pr-review-poll/env" \
  -E PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin" \
  -E PR_REVIEW_POLL_DRY_RUN=1 \
  -E PR_REVIEW_POLL_STATE_DIR="$HOME/.local/state/pr-review-poll-dry-run" \
  "$HOME/.agents/agent-rules/automations/pr-review-poll/pr_review_poll.py" \
  run --since "$(date -d '1 day ago' +%s)"
```

Link the service:

```bash
systemctl --user link \
  ~/.agents/agent-rules/automations/pr-review-poll/systemd/pr-review-poll.service
```

```bash
systemctl --user daemon-reload
```

Create the schedule in an Orca terminal in a local Git workspace. The poll
service uses `REVIEW_CWD` to find the workspace for review tabs.

```bash
"$ORCA_CLI_COMMAND" automations create \
  --name "Slack PR review poll" --trigger '* * * * *' \
  --workspace active --provider codex --reuse-session \
  --precheck 'systemctl --user start --no-block pr-review-poll.service &&
    exit 1' \
  --prompt 'Run systemctl --user start pr-review-poll.service once.'
```

The scheduled precheck starts the service and exits with status 1 to suppress
the extra agent turn. Orca records the run as skipped by the precheck. The
service journal records the poll outcome. Orca's Run now action bypasses the
precheck and uses the saved Codex prompt to start the same service.

If Codex is unavailable, start a poll manually so the service can use Claude:

```bash
systemctl --user start pr-review-poll.service
```

Follow the runs:

```bash
journalctl --user -u pr-review-poll.service -f
```

Each start, wake, skip and retirement is also appended to
`~/.local/state/pr-review-poll/events.log`. Disable **Slack PR review poll** in
Orca to stop scheduling new polls.

## Limits

- It runs while Orca's local scheduler and the user service manager are
  available. After a gap, the next poll searches from the last successful poll.
- If no poll succeeds for 15 minutes, for example because the Slack connector
  needs reauthorizing in claude.ai, it sends a desktop notification, repeated
  at most hourly.
- Slack's search index can lag a message by up to a minute or so.
- Sessions are tracked by their Orca pane. If a tab is closed or Orca loses it,
  the session is forgotten and the next request for its pull requests starts a
  new one. Requests that cannot start for 15 minutes send a desktop
  notification.
- A message whose pull request link the poll cannot pass on is rejected and
  logged; it is retried until it falls out of the 30-minute overlap.
