# Agent Rules

Personal defaults for Codex, Claude Code and Hermes. Start with
[AGENTS.md](AGENTS.md) and load linked guides as needed.

## Install

Run from the repo root on Linux or macOS with Python 3.10+.

```bash
python3 scripts/install.py
```

The installer copies a standalone snapshot to `~/.agents/agent-rules/`.
Rerun after changing rules or adding a Hermes profile. Start a fresh session
to pick up changes. The source worktree can then be removed.

| Runner | Installed defaults |
| --- | --- |
| Codex | `~/.codex/AGENTS.md` links to the shared file |
| Claude Code | `~/.claude/CLAUDE.md` links to the same file |
| Hermes | Managed section in `$HERMES_HOME/SOUL.md` and recognized profiles |

Claude links `~/.claude/rules/agent-rules` to `rules/scoped/`, preserving
`paths` filters. Codex follows AGENTS.md links. The installer links
[github-cli](skills/github-cli/SKILL.md) and [sql-indexes](skills/sql-indexes/SKILL.md)
under `~/.agents/skills/` for Codex and `~/.claude/skills/` for Claude.

Hermes defaults to `~/.hermes/`. The installer preserves text outside the
managed section and skips bare, deleted and symlinked profile directories.
[Hermes defaults](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)
apply to TUI and gateway sessions sharing a home.

Install on each execution host, including remote gateways. Check the effective
entry for Orca profiles, custom accounts, `CODEX_HOME`, `HERMES_HOME`, SSH and
WSL. Point other runners at the snapshot. Keep project instructions separate.

### Backups and limits

* Replaced files, old snapshots and retired skill links go under
  `~/.agents/backups/agent-rules/`. External Hermes homes use the backup's
  `hermes-home/` directory. Only legacy OpenCode links to these defaults
  are archived.
* On failure the installer attempts to restore every entry, reports any
  rollback errors with the backup location and re-raises the original error.
* Installation stops before replacement if a complete Hermes `SOUL.md` exceeds
  20,000 characters or a skill name or description exceeds 64 or 1,024
  characters respectively. Codex's 32 KiB `project_doc_max_bytes` applies
  to project instructions. Global defaults have separate scope.

## Context budget

Resolve installed guide links under `~/.agents/agent-rules/`. Load only the
topics needed for the task.

## Private context

Keep reusable preferences here. Keep organization rules, credentials,
project facts and session history private. Use `~/.agents/CONTEXT.md` to
match owners or paths to a short private index, then read relevant notes.
Verify historical claims and archive superseded feedback.

## Validation

From the repo root, test installation, runner limits, backups, private
context preservation and rollback.

```bash
python3 -m unittest discover -s tests -v
```

CI also lints Markdown.

## License

### GPL v3.0

[rules/scoped/rust.md](rules/scoped/rust.md) derives from
[Canonical's Rust Best Practices](https://canonical.github.io/rust-best-practices/)
and is licensed under the GNU General Public License v3.0.

### MITNC-1.0

Original project material previously licensed under MIT is available under
[MIT + NO CLAUDE (MITNC-1.0)](https://github.com/0xmichalis/agent-rules/blob/main/LICENSE-MITNC).
Third-party material keeps its original license.

## Contributing

Keep instructions scoped and consequential. Omit language basics and rules
already enforced by tooling. Follow each file's license.
