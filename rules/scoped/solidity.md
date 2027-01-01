---
paths:
  - "**/*.sol"
---

# Solidity

* Use named imports and local interface conventions. Put NatSpec on the
  interface and use `@inheritdoc`. Explain subtle implementation invariants.
* Authorize before external calls. Apply checks-effects-interactions where
  appropriate. State trust boundaries, bound collection work and use
  SafeERC20 for compatible transfers.
* Support permit where possible and approvals for tokens or contract wallets
  without ERC-2612. Handle front-running and replay.
* Round to preserve value. Test zero, boundary, extreme and adversarial inputs.
* For Uniswap v4, verify deployed periphery interfaces. Initialize and add
  initial liquidity atomically with slippage protection.
* Justify assembly. Prove memory layout and bounds. Never treat storage or
  calldata as memory or exceed allocations. Bubble raw revert data.
* Add regression, fuzz and invariant tests. Compare optimized and assembly
  paths with a straightforward reference.

See [OpenZeppelin ERC20 and permit](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20)
and [Solidity conventions](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/GUIDELINES.md#solidity-conventions).
