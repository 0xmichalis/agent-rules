# Test pyramid

Cover each behavior and regression at the lowest tier that can expose it.

* **Unit** — Assert observable results for representative inputs, boundaries
  and failures. Use deterministic inputs and local doubles for slow or
  external dependencies. Use coverage reports to find gaps and review assertions.
* **Integration** — Use real collaborators on both sides of the narrowest
  relevant boundary. Control dependencies outside it.
* **End to end** — Keep a few independent user journeys through the running
  application's public entry points. Control test data and verify each whole
  journey.

When a broad test exposes a bug, add a focused regression. Retain the broad
test if it covers a distinct boundary or journey. Run fast CI checks before
broader suites.

See [Test Pyramid](https://martinfowler.com/bliki/TestPyramid.html),
[The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)
and [Test Coverage](https://martinfowler.com/bliki/TestCoverage.html).
