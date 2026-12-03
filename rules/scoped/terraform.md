---
paths:
  - "**/*.tf"
  - "**/*.tf.json"
  - "**/*.tfvars"
  - "**/*.tfvars.json"
  - "**/*.tftest.hcl"
---

# Terraform

Warn before continuing when a change, plan or command matches one of these.

* State stores every attribute of every tracked resource and data source in
  plain text; `sensitive` only hides display. Before adding or importing one,
  check which attributes carry a credential. Prefer write-only arguments and
  ephemeral resources. A value the provider computes, such as a cache auth
  string, cannot be kept out: restrict who reads state instead.
* Never import a secret version or another object whose payload the provider
  reads back: the live value lands in state and later plans show no changes.
  Import the container only and manage the value outside Terraform. Where a
  placeholder version is tracked, guard it with a postcondition. Test on a
  throwaway object before trusting write-only arguments to protect an import.
* Prefer `import` blocks to `terraform import`. The command writes state at
  once, before any review or check. A block is planned, and a condition that
  fails during planning stops it before state is written.
* "No changes" is not evidence of what state holds: `ignore_changes` hides the
  difference. Inspect state, printing names and lengths, never values.
* Removing a block, a `for_each` key or a `count` element destroys the object.
  To stop managing without destroying, use a `removed` block with
  `destroy = false`. It cannot name one `for_each` instance: for that, run
  `terraform state rm` before any apply and say so in the PR.
* Read every `must be replaced` line. Replacing a database, key, bucket or
  secret version destroys the original. Renames need `moved` blocks, and `count`
  indexes shift: key `for_each` by stable names.
* In the Google provider, `*_iam_policy` and `*_iam_binding` remove members they
  do not list, including grants made elsewhere. Use `*_iam_member` unless
  exclusivity is intended.
* A saved plan file embeds state and sensitive values: keep it out of the
  repository and delete it after the apply. Versioned state keeps old
  generations, so rotate a credential after removing it from state.
* Refresh reads every tracked object with your credentials, secret payloads
  included. `-refresh=false` skips managed resources only: data sources are
  still read. Use `-lock=false` only for a plan that will not be applied.
* A module change reaches every caller. List callers by the module's source path
  and plan each one; keep `required_version` consistent across them.
* Apply from the merged default branch. An apply from a feature branch leaves
  state ahead of it, and the next apply from the default branch reverts or
  destroys the difference.
* After a `-target` apply, run a full plan and account for every change that
  remains.

References: [sensitive data in state](https://developer.hashicorp.com/terraform/language/state/sensitive-data),
[import blocks](https://developer.hashicorp.com/terraform/language/import),
[removing resources](https://developer.hashicorp.com/terraform/language/resources/syntax#removing-resources).
