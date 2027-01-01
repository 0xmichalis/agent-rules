---
paths:
  - "**/*.rs"
---

# Rust

* Follow local style, rustfmt and clippy. Import repeated paths. Group
  related work with blank lines between groups.
* Keep capturing closures near use. Prefer named functions without captures.
  Put short branches first when clearer. Avoid empty arms and filler comments.
* Justify `#[allow(dead_code)]`. Remove code your change made obsolete.
* Parameterize SQL. Wrap dependent writes in a transaction. Follow local
  conventions for checked macros or runtime queries. Regenerate offline
  caches only on a dedicated local database with committed migrations.
* Assert exact results for exact contracts. Justify numerical tolerances.

Derived in part from
[Canonical's Rust Best Practices](https://canonical.github.io/rust-best-practices/)
under GPL v3.0. See the [license details](../../README.md#gpl-v30).
