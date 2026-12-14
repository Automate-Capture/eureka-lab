# EurekaLab

EurekaLab (import name `sandbox_science`) runs Python code written by an AI agent in a separate process, refuses it if its estimated cost is over a budget, records every run in a Git repository, and can flag results that look like the agent gaming its own score.

!!! note "Status"
    An experimental implementation, installed from source and not published to PyPI. It has been exercised only by the tests in `tests/` (budget, provenance, reward-hacking checks and packaging). No real agent workload and no performance result is recorded in the repository. It is a convenience wrapper, not a security boundary: see [Architecture](architecture.md#what-it-does-not-do).

## Quick start

```python
import tempfile
from sandbox_science import Sandbox, ExperimentRequest

sandbox = Sandbox(workspace=tempfile.mkdtemp())

request = ExperimentRequest(
    code="print('hello from the sandbox')",
    budget=10.0,
    timeout_seconds=5,
    memory_limit_mb=256,
)

result = sandbox.submit(request)
print(result.success)                  # True
print(result.run_log.stdout.strip())   # hello from the sandbox
print(result.cost_actual.total_cost)   # cost computed from the run time
print(result.provenance.sha)           # Git commit holding the results
```

See [Installation](getting-started/installation.md), the [Quick Start guide](getting-started/quick-start.md) and the [API Reference](reference.md).
