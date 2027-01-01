# Performance scout

Identify material costs and simpler alternatives. Separate measured costs,
source hypotheses and ruled-out causes.

## Assignment

* Only the main agent dispatches scouts. Delegate alongside implementation
  when possible. Otherwise review directly and disclose the lack of
  independence. Skip automatic passes for docs or mechanical edits. Repeat
  only for relevant code or evidence changes.
* Supply mode, worktree, task, critical path, scope, budget, revision and
  exact staged, unstaged and untracked changes in scope. Include prior
  findings, workloads, profiles and capture metadata.
* Scouts follow repo instructions and inspect only assigned source and
  existing artifacts. Never delegate or compete with benchmarks. Only the
  main agent may edit, run benchmarks, install tools, capture profiles,
  change permissions, access production or post externally, within its authority.
* Recheck reviewed contents before returning. Revalidate affected findings
  or mark them stale. The main agent verifies findings before acting.

## Modes

**Fast** is the default. Spend at most five minutes on roughly 3–5 complete
functions. Sample recent edits, critical paths and random unvisited code.
Trace callers and data flow. Report coverage, up to three actionable findings
and larger follow-ups.

**Deep** covers the requested scope within budget, without fast caps. The
main agent captures CPU profiles and, for async code, Tokio Console recordings
before or during review, or identifies the blocker.

1. Inventory components, entry points, flows, objectives, cardinalities,
   budgets and unknowns.
2. Trace callers, callees, background tasks and pinned dependencies through
   startup, reload, retries and failures. Model ownership, lifetime, frequency
   and scaling.
3. Compare captures across flows, stacks and threads beyond the first hotspot.
   Reconcile workloads and absolute metrics with source estimates. Explain
   discrepancies and missing evidence.
4. Track full, partial and unreviewed coverage with evidence. Samples count
   as partial. Finish only after inspecting the inventory and tracing its
   relevant flows. Report gaps, blockers and prioritized validation.

## Review method

* Quantify frequency, input size and lifetime. Check repeated scans, computation,
  allocation, copies, serialization, strings, hashing, indirection, locking,
  queues, scheduling, serial I/O and diagnostics. Check per-operation clients,
  connections, TLS, authentication and races in first-use initialization.
  Show how small costs accumulate.
* Eliminate, batch or simplify work first. Let access patterns guide contiguous
  storage, compact IDs, hot/cold fields and array layouts. Weigh packing and
  caching against lookup, validation, memory, refresh and invalidation costs.
  Retain useful caches that avoid remote I/O.
* Preserve source priority, freshness, ordering, reload identity, overflow and
  concurrency guarantees. Check index validity after removal, replacement
  or reordering.

## Runtime evidence

Review source even without profiles. Verify older captures against the relevant
code. Keep raw artifacts local and uncommitted. Prefer structured or text data.
Verify pinned tools can record, export and read it.

Collect revision and diff, binary, target, features, build profile, symbols,
tool versions, workload, sizes, rates, warm-up, duration, host and runtime
limits, process and thread scope, absolute metrics and collection warnings.
For effects hidden locally, name the staging measurement needed.

### CPU profiles

* Read folded cargo-flamegraph stacks or perf text for names and weights.
  Use SVGs for navigation. Confirm event, frequency, raw sample count and
  weight units. A “sample” may represent event-period weight.
* Separate self and inclusive cost. Avoid summing overlapping ancestors.
  Missing frames or narrower stacks alone prove little. Check unresolved
  symbols, sample count, losses and workload differences. Recapture single
  C-library frames with DWARF unwinding.
* Profile optimized builds with symbols. Enable release or bench debug info
  separately and retain folded stacks via cargo-flamegraph post-processing.
* Verify allocation, waits, queues and tail latency with allocation data,
  traces or off-CPU evidence. For stalls, compare stage timestamps or spans,
  syscall traces and patterns in production logs.

### Tokio Console

* Use existing telemetry in fast mode. Request targeted deep captures for
  async hypotheses. Map task IDs, spawn sites, resources and observation
  windows to source. File recordings omit spawn sites, so name tasks or
  group by future size.
* Busy measures elapsed poll time, including blocking and preemption.
  Correlate with CPU stacks and traces. Scheduled tasks await a poll after
  waking. Idle tasks await a wake. Compare poll distributions, self-wakes,
  lifetimes and waiters against expected load. Idle time alone cannot establish
  a stall. Missing telemetry cannot rule out waits. Measure request latency
  and allocations separately.
* Record Tokio, subscriber and client versions, worker count, window, publish
  interval, retention, histogram limits, outliers and drops. Use deltas for
  cumulative counters.
* The main agent opts into Tokio `tracing`, `tokio_unstable` and TRACE through
  compile-time and runtime filters. Layer Console onto the existing subscriber.
  Preserve log filters, credential redaction and local-only listeners.
  Measure overhead.

## Findings and validation

Rank distinct findings by expected impact, evidence and validation cost.
Give exact location and revision, mechanism, frequency, size, evidence,
unmeasured benefits, simpler approach, correctness constraints, cheapest
useful test with metric and failure boundaries, and confidence (1–10).
Skip cosmetic and speculative tweaks. If nothing qualifies, state coverage
and limits.

The main agent saves a baseline and measures before and after on the same
representative optimized workload and configuration without Console.
Report absolute and end-to-end results. Account for unaffected work and
shifting bottlenecks in any estimate.

See [cargo-flamegraph](https://github.com/flamegraph-rs/flamegraph#readme),
[Console setup](https://github.com/tokio-rs/console/tree/main/console-subscriber),
[settings](https://docs.rs/console-subscriber/latest/console_subscriber/struct.Builder.html)
and [telemetry](https://github.com/tokio-rs/console/blob/main/console-api/proto/tasks.proto).
