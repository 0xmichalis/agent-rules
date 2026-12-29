# PR review poll

Starts an agent review session in Orca when someone mentions you in Slack with a
link to a pull request in your GitHub organization. The poll uses your connected
Slack account.

## How it works

Every minute, Orca's local scheduler runs the [launcher](run) as a precheck.
The launcher loads your settings and runs [the Python poller](pr_review_poll.py)
directly. A nonblocking lock prevents scheduled and manual polls from
overlapping. Each poll has three steps.

1. Housekeeping. Every three minutes it checks the pull requests of the sessions
   it started. New commits, new comments from people or a new Slack request are
   sent to the session's agent as a message. A busy agent takes it after its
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

Review sessions wait for your approval. When a pull request is ready, the
agent sends a push notification if it can. Open its tab in Orca and ask it
to approve.

## Requirements

- Linux with Python 3.10 or later, util-linux `flock` and GNU `timeout`.
- Orca's local scheduler and an Orca workspace containing `REVIEW_CWD`.
- For the primary poll, `codex` on the launcher's `PATH` and a ChatGPT account
  with Slack connected to the same workspace and access to GPT-6.1 Terra.
- For fallback, `claude` on the launcher's `PATH` and Claude Code signed in to
  claude.ai with the Slack connector connected.
- `gh` signed in with access to the organization.

The launcher searches `~/.local/bin`, `/usr/local/bin`, `/usr/bin` and `/bin`.

## Set up

If you have the old systemd timer, disable it before installing the snapshot.

```bash
systemctl --user disable --now pr-review-poll.timer
```

If an existing Orca automation starts the systemd service, pause it. Wait for
any running poll to finish. If you linked the service from the old snapshot,
remove that link and reload the user manager before replacing the snapshot.

```bash
unlink "$HOME/.config/systemd/user/pr-review-poll.service"
```

```bash
systemctl --user daemon-reload
```

Install the snapshot from the repository root.

```bash
python3 scripts/install.py
```

Create the configuration directory and link the installed launcher. The link
command saves a numbered backup if a local `run` file already exists.

```bash
mkdir -p "$HOME/.config/pr-review-poll"
```

```bash
ln -sT --backup=numbered \
  "$HOME/.agents/agent-rules/automations/pr-review-poll/run" \
  "$HOME/.config/pr-review-poll/run"
```

The launcher sources `~/.config/pr-review-poll/env` as shell code. Use only
trusted shell assignments, one per line. Quote paths containing spaces.

```bash
vi "$HOME/.config/pr-review-poll/env"
```

| Variable | Value |
| --- | --- |
| `SLACK_USER_ID` | Your Slack member ID |
| `SLACK_DOMAIN` | Your workspace domain, such as `example.slack.com` |
| `GITHUB_ORG` | The GitHub organization whose pull requests you review |
| `GITHUB_LOGIN` | Your GitHub username |
| `REVIEW_CWD` | Absolute path inside the Orca workspace for review tabs |
| `ORCA_CLI_COMMAND` | Value of `$ORCA_CLI_COMMAND` in an Orca terminal |

On Linux, a bare `orca` outside Orca's terminals can start the GNOME screen
reader.

`REVIEW_AGENT` and `REVIEW_MODEL` can override the reviewer. Leave both unset
to follow the Codex subscription default. Every review requests `max` effort.
You can remove any old `REVIEW_EFFORT` setting because the poll ignores it.

Replay the last day without starting review sessions. The launcher keeps
replay state in the `dry-run` subdirectory of the poller's state directory.

```bash
"$HOME/.config/pr-review-poll/run" --dry-run --since "$(date -d '1 day ago' +%s)"
```

## Schedule in Orca

For a new schedule, run this in an Orca terminal in a local Git workspace.
If **Slack PR review poll** already exists, update its precheck, timeout and
prompt in Orca using the values below and re-enable it. Keep one schedule.

```bash
"$ORCA_CLI_COMMAND" automations create \
  --name "Slack PR review poll" --trigger '* * * * *' \
  --workspace active --provider codex --reuse-session \
  --precheck '"$HOME/.config/pr-review-poll/run" >/dev/null 2>&1 && exit 10' \
  --precheck-timeout 600 \
  --prompt 'Run "$HOME/.config/pr-review-poll/run" once and report its status.'
```

## Check a run

Orca records scheduled runs as `skipped_precheck` because the precheck does
the work. Exit 10 means the poll succeeded and Orca skipped the extra agent
turn. Exit 75 means another poll held the lock. Other failures also skip
the agent turn. Check the precheck result and the poller's event log.

```bash
tail -F "$HOME/.local/state/pr-review-poll/events.log"
```

Look for a `polled` event with `searched` set to `true` or a `poll_failed`
event with the reason. Orca's **Run now** bypasses the precheck and asks
Codex to run the launcher. To poll directly, even when Codex is unavailable,
run the launcher yourself.

```bash
"$HOME/.config/pr-review-poll/run"
```

Disable **Slack PR review poll** in Orca to stop scheduling new polls.

## Limits

- Polls run while Orca's local scheduler is available. The launcher sends
  SIGTERM after 590 seconds and SIGKILL five seconds later if needed, within
  Orca's 600-second precheck timeout. After a gap, the next poll searches
  from the last successful poll.
- If no poll succeeds for 15 minutes, for example because the Slack connector
  needs reauthorizing in claude.ai, it sends a desktop notification, repeated
  at most hourly.
- Slack can take several minutes to index a message.
- Sessions are tracked by their Orca pane. If a tab is closed or Orca loses it,
  the session is forgotten and the next request for its pull requests starts a
  new one. Requests that cannot start for 15 minutes send a desktop
  notification.
- A message whose pull request link the poll cannot pass on is rejected and
  logged; it is retried until it falls out of the 30-minute overlap.
