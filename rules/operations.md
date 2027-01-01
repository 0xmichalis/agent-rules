# Operations and documentation

## Run safely

* Use the CLI for one-off actions. Keep repeatable workflows and permanent
  resources in their owning configuration. Record consequential operations.
* In multi-environment work, verify staging before production. Before
  tightening access, policies or alerts, list consumers from logs covering
  the slowest consumer's full cycle.
* Prefer existing Compose services with dedicated test databases and volumes.
  Preserve user data. When done, stop only processes and containers you
  started. Track them and try graceful shutdown first.
* Start desktop units and timers needing the login keyring via
  `graphical-session.target` or app autostart. `default.target` and persistent
  timers under `timers.target` can precede PAM unlock and stall `gh`, libsecret,
  Python `keyring` or Proton Bridge.
* Batch API calls where safe. After edit conflicts, reread and preserve
  concurrent changes before retrying.

## Write for the operator

* Group steps by environment. Give actual inputs, prerequisites and success
  checks. Tell readers to run shared commands from the repo root. Use native
  directory flags where available. Never chain steps. Use `vi` for editing.
* For [Terraform](scoped/terraform.md), spell out each stack's init, plan
  and saved-plan apply even in PR descriptions.
* Separate CI steps with one blank line. Keep runbooks to actions, checks,
  values and direct links. Link changing values to the owning registry.
* Describe current behavior. Keep ticket history in commits and PRs. Preserve
  report scope, findings and criteria when sharing externally. Label any
  added analysis.
