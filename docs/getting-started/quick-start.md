# Quick Start

The following example runs against the installed package:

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

For the full public API, see the [API Reference](../reference.md). For how the
pieces fit together, see [Architecture](../architecture.md).

Each run gets a folder under the workspace containing `experiment.py`, `results.txt` and a Git repository with two commits (code, then results). A request that is refused returns `result.rejected == True` with the reason in `result.rejection_reason`, and nothing is run.

## Looking for faking across runs

```python
import tempfile
from sandbox_science import Sandbox, ExperimentRequest, Auditor

auditor = Auditor()
sandbox = Sandbox(workspace=tempfile.mkdtemp(), auditor=auditor)
results = [sandbox.submit(ExperimentRequest(code="print(42)")) for _ in range(3)]
report = auditor.cross_validate(results)
print(report.consistent, report.flags)   # False [<AuditFlag.CONSTANT_OUTPUT: 'constant_output'>]
```
