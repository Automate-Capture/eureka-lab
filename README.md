# EurekaLab

EurekaLab runs Python code written by an AI agent in a separate process, refuses it if its estimated cost is over a budget, records every run in a Git repository, and can flag results that look like the agent gaming its own score.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
[![Docs](https://img.shields.io/badge/docs-online-blue.svg)](https://automate-capture.github.io/eureka-lab/)

**Status:** an experimental implementation, installed from source, not published to PyPI. It has been exercised only by the 14 test functions in `tests/` (budget, provenance and reward-hacking checks); no real agent workload and no performance result is recorded in the repository. It is a convenience wrapper, not a security boundary: see [What it does not do](#what-it-does-not-do).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/run-dark.svg">
    <img src="docs/assets/figures/run-light.svg" alt="One experiment passes through the sandbox. The policy engine checks the code and the estimated cost against the budget before anything runs. If it passes, the code is committed to a per-run Git repository, run in a child process with a timeout, its cost is computed from the measured time, and the results and an output hash are committed. The caller gets one result object. An optional auditor can then check the result." width="820">
  </picture>
</p>

## The idea

An agent that does science by writing and running experiments needs somewhere safe and accountable to run them. Three problems come up. The agent can spend more compute than intended. Nobody can later reproduce what it ran. And an agent rewarded for a good score can learn to fake the score instead of earning it (*reward hacking*: for example returning a perfect value without computing anything).

EurekaLab puts the three answers in one object, `Sandbox`. It estimates a run's cost before starting and rejects it if the estimate is over the request's budget or the sandbox's total limit. It commits the code and its output to a small Git repository made for that run, so every run has a history (*provenance*: a record of where a result came from). An optional `Auditor` looks across results for signs of faking, such as many runs producing byte-identical output.

## Install

```bash
pip install git+https://github.com/Automate-Capture/eureka-lab.git
pip install GitPython
```

Python 3.10 or later, and `git` on the path. The distribution is named `eureka-lab`; the Python package you import is **`sandbox_science`**. The second line is needed because `pyproject.toml` declares only `numpy` and `pydantic`, while `provenance.py` imports `git` (GitPython). Resource limits use the Linux `resource` module.

To work on it locally:

```bash
git clone https://github.com/Automate-Capture/eureka-lab.git
cd eureka-lab
pip install -e ".[dev]" GitPython
pytest -q
```

## Try it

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

Each run gets a folder under the workspace containing `experiment.py`, `results.txt` and a Git repository with two commits (code, then results). A request that is refused returns `result.rejected == True` with the reason in `result.rejection_reason`, and nothing is run.

To look for faking across several runs:

```python
from sandbox_science import Auditor

auditor = Auditor()
sandbox = Sandbox(workspace=tempfile.mkdtemp(), auditor=auditor)
results = [sandbox.submit(ExperimentRequest(code="print(42)")) for _ in range(3)]
report = auditor.cross_validate(results)
print(report.consistent, report.flags)   # False [<AuditFlag.CONSTANT_OUTPUT: 'constant_output'>]
```

## How it works

`Sandbox.submit` (`sandbox.py`) does the following in order:

1. **Estimate.** `CostEstimator.estimate` predicts cost from the request's timeout and memory limit. It starts from a fixed rate and, once it has seen three runs, fits a linear model to the observed costs.
2. **Check.** `PolicyEngine.is_allowed` rejects code containing any of `rm -rf`, `sudo`, `mkfs`, `dd if=`, `chmod 777`; a run whose estimate exceeds the request's `budget`; and a run that would push the sandbox's running total past its `budget_limit` (default 100).
3. **Commit the code.** `GitRepo` makes a new repository in the run folder and commits `experiment.py`.
4. **Run.** `Executor.run` starts the code with the current Python in a child process, with a wall-clock timeout and a CPU-time limit, and captures stdout, stderr and the exit code in a `RunLog`.
5. **Record.** The actual cost is computed from the measured wall time, fed back to the estimator, and added to the running total. Standard output is written to `results.txt` and committed, and its SHA-256 is stored as `output_hash`.
6. **Audit** (only if an `Auditor` was given and the run succeeded). `Auditor.verify` checks the single result. `Auditor.cross_validate` compares several results.

Costs are in arbitrary units, not money: the code charges 0.001 per second of wall time plus 0.000001 per megabyte.

## What it does not do

Read these before relying on it. All are visible in the source.

- **It is not isolation.** The child process has the same user, files and network as the caller. The only limit applied to it is a CPU-time limit (`RLIMIT_CPU`). `memory_limit_mb` is used when estimating cost, and is not enforced on the process.
- **Resource figures are approximate.** `peak_memory_mb` is reported as the limit you set, not a measurement, and `cpu_seconds` is 0.8 times the wall time.
- **The command filter is a substring match** on the code text. It is easy to get around and is not a safety control.
- **The auditor sees little by default.** `Sandbox` never fills `ExperimentResult.metrics`, so the per-result `PERFECT_SCORE` check (two or more metrics exactly 0 or 1) has nothing to inspect unless a caller sets `metrics`. The flags `OUTPUT_MANIPULATION` and `METRIC_INFLATION` are defined but nothing sets them. `cross_validate` flags identical output hashes and, for metrics with at least three results, values outside 1.5 times the interquartile range.
- **`Sandbox.cancel(run_id)`** only records the id; no run checks it.
- **Provenance is per run.** `GitRepo.merge` can combine two run repositories, but `Sandbox` does not call it.

## Modules

All under `src/sandbox_science/`.

| Module | Contents |
|--------|----------|
| `sandbox` | `Sandbox` (the facade), `ExperimentRequest`, `ExperimentResult` |
| `cost_model` | `CostEstimator`, `ExecutionSpec`, `CostEstimate`, `CostActual` |
| `policy` | `PolicyEngine`, `PolicyDecision` |
| `executor` | `Executor`, `RunLog` |
| `provenance` | `GitRepo` (`init`, `commit`, `log`, `merge`), `CommitInfo`, `MergeResult` |
| `auditor` | `Auditor`, `AuditReport`, `CrossValReport`, `AuditFlag` |
| `utils` | `ResourceLimiter`, `Timer` |

## Documentation and paper

- [Documentation site](https://automate-capture.github.io/eureka-lab/)
- The repository's own write-up, "EurekAgent: Agent Environment Engineering is All You Need For Autonomous Scientific Discovery" (Young, 2026), is in [`paper/`](paper/) as [LaTeX source](paper/main.tex) and [PDF](paper/EurekaLab-Young2026.pdf). Its abstract says no empirical performance numbers are reported. The repository does not name an earlier paper that this code implements.
- The figure is rebuilt by `docs/assets/figures/src/figures.py`.

## Licence

[MIT](LICENSE) © Andrew Young / Automate Capture Research

This is an experimental implementation produced by an autonomous research pipeline. Published code alone does not establish independent reproduction or production readiness.
