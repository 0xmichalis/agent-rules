---
paths:
  - "**/*.tf"
  - "**/*.tf.json"
  - "**/*.tfvars"
  - "**/*.tfvars.json"
  - "**/*.tftest.hcl"
---

# Terraform

Warn before proceeding when any risk below applies.

## State and secrets

* Check credential fields before adding or importing resources or data
  sources. Treat state as plaintext. `sensitive` only hides output. Prefer
  write-only arguments and ephemeral resources. Restrict state readers for
  unavoidable computed secrets.
* Never import versions or objects whose payload the provider reads back.
  Import the container, manage values externally and guard tracked placeholder
  versions with postconditions. Test write-only imports on disposable objects.
* Prefer `import` blocks with plan-time checks. `terraform import` writes
  state immediately. A clean plan can hide drift via `ignore_changes`. Inspect
  attribute names and lengths only.
* Saved plans contain state and secrets. Keep them outside the repo and
  delete after apply. Rotate removed credentials because state history persists.

## Destructive changes

* Removing blocks, keys or count elements can destroy resources. To detach,
  use `removed` with `destroy = false`. For one `for_each` instance, run
  `terraform state rm` before applying and document that step in the PR.
* Check every `must be replaced` line for data loss, including databases,
  keys, buckets and secret versions. Rename with `moved`. Prefer stable
  `for_each` keys over shifting `count` indexes.
* Google `*_iam_policy` and `*_iam_binding` can revoke grants managed elsewhere.
  Use `*_iam_member` unless exclusivity is intended.

## Plan and apply

* List every module caller by source path. Plan each and align `required_version`.
* Write separate `terraform init`, plan with `-out` and saved-plan apply commands
  for each stack, including in PRs. Use `-chdir` with each repo-relative path.
* Respect project permissions and refresh behavior. Planning can have side
  effects. Refresh can read secret payloads with your credentials.
  `-refresh=false` skips managed resources but still reads data sources.
  Only use `-lock=false` for plans you won't apply.
* Inspect plans before applying. Apply from the merged default branch to
  avoid later reversions. After `-target`, run a full plan and explain every
  remaining change.

See [state](https://developer.hashicorp.com/terraform/language/state/sensitive-data),
[imports](https://developer.hashicorp.com/terraform/language/import) and
[removal](https://developer.hashicorp.com/terraform/language/resources/syntax#removing-resources).
