# Tiger Style

Prioritize safety, performance and developer experience in that order.

* Bound bytes, items, queues, concurrency, retries and elapsed time using
  provider contracts or representative workloads. Define behavior at each
  limit. Require progress in loops and pagination.
* Validate inputs before costly work or mutations. Express invariants in
  types where practical. Assert programmer errors. Handle operational
  failures, cancellation, retries and partial writes. Verify persisted data
  on read.
* Keep state transitions and data flow explicit. Prefer small interfaces
  and suitable existing dependencies. Test limits, the first rejected
  value and failure paths.
* Estimate network, storage, memory and CPU costs. Batch work when fixed
  costs dominate. Reuse fetched or parsed data. Measure optimized builds
  on representative workloads.
  Use the [performance scout](performance-scout.md) when applicable.
* Follow local conventions. Use fixed widths where interfaces require them.
  Base allocation and layout on runtime needs and measurements.

See [Tiger Style](https://tigerstyle.dev/) and the
[TigerBeetle guide](https://github.com/tigerbeetle/tigerbeetle/blob/main/docs/TIGER_STYLE.md).
