# Architecture

`Sandbox.submit` (`sandbox.py`) passes one request through these steps in order:

```mermaid
flowchart LR
    A["Cost estimate"] --> B["Policy check"]
    B --> C["Commit code"]
    C --> D["Run in child process"]
    D --> E["Commit results"]
    E --> F["Audit (optional)"]
```

1. **Estimate.** `CostEstimator.estimate` predicts cost from the request's timeout and memory limit. It starts from a fixed rate and, once it has seen three runs, fits a linear model to the observed costs.
2. **Check.** `PolicyEngine.is_allowed` rejects code containing any of `rm -rf`, `sudo`, `mkfs`, `dd if=`, `chmod 777`; a run whose estimate exceeds the request's `budget`; and a run that would push the sandbox's running total past its `budget_limit` (default 100).
3. **Commit the code.** `GitRepo` makes a new repository in the run folder and commits `experiment.py`.
4. **Run.** `Executor.run` starts the code with the current Python in a child process, with a wall-clock timeout and a CPU-time limit, and captures stdout, stderr and the exit code in a `RunLog`.
5. **Record.** The actual cost is computed from the measured wall time, fed back to the estimator and added to the running total. Standard output is written to `results.txt` and committed, and its SHA-256 is stored as `output_hash`.
6. **Audit** (only if an `Auditor` was given and the run succeeded). `Auditor.verify` checks the single result. `Auditor.cross_validate` compares several results.

Costs are in arbitrary units, not money: 0.001 per second of wall time plus 0.000001 per megabyte.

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

## What it does not do

- **It is not isolation.** The child process has the same user, files and network as the caller. The only limit applied to it is a CPU-time limit (`RLIMIT_CPU`). `memory_limit_mb` is used when estimating cost and is not enforced on the process.
- **Resource figures are approximate.** `peak_memory_mb` is reported as the limit you set, not a measurement, and `cpu_seconds` is 0.8 times the wall time.
- **The command filter is a substring match** on the code text. It is easy to get around and is not a safety control.
- **The auditor sees little by default.** `Sandbox` never fills `ExperimentResult.metrics`, so the per-result `PERFECT_SCORE` check (two or more metrics exactly 0 or 1) has nothing to inspect unless a caller sets `metrics`. The flags `OUTPUT_MANIPULATION` and `METRIC_INFLATION` are defined but nothing sets them. `cross_validate` flags identical output hashes and, for metrics with at least three results, values outside 1.5 times the interquartile range.
- **`Sandbox.cancel(run_id)`** only records the id; no run checks it.
- **Provenance is per run.** `GitRepo.merge` can combine two run repositories, but `Sandbox` does not call it.
