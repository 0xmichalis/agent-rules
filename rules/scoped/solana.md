---
paths:
  - "**/programs/**/*.rs"
  - "**/Anchor.toml"
---

# Solana programs

* Check feature activation and transaction, CU and CPI limits against the
  target cluster and pinned SDK.
* Before mutation validate owners, types, versions, signer authority,
  writability and relationships, including read-only references. Reject
  forbidden aliases. Verify Anchor wrapper guarantees. Document the actual
  validation in every `CHECK` comment.
* Prefer framework constraints for initialization, ownership, relationships
  and PDA seeds. Derive canonical bumps at initialization. Validate stored
  bumps and all supplied addresses and bumps. Bind authority domains explicitly.
* Authorize transitions. Test initialization, reinitialization and
  `init_if_needed`. Verify close and revival against pinned Anchor behavior.
* Validate CPI program IDs and signer seed authority. Respect runtime call
  restrictions and revalidate affected state as needed afterward.
* Use checked arithmetic for critical values. Handle errors and enable
  overflow checks in deployment profiles. Derive rounding from economic
  invariants. Avoid silent saturation and blanket flooring.
* Test hostile or substituted accounts, missing signers, duplicate mutable
  accounts, malformed layouts, arithmetic limits, oracle manipulation and
  invalid transitions. Prove authorization and value conservation.

See [Anchor](https://www.anchor-lang.com/docs),
[account wrappers](https://www.anchor-lang.com/docs/references/account-types)
and [Sealevel attacks](https://github.com/coral-xyz/sealevel-attacks).
