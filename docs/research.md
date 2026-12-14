# Research Background

The repository's write-up is titled "EurekAgent: Agent Environment Engineering is All You Need For Autonomous Scientific Discovery" (Young, 2026). The LaTeX source is `paper/main.tex` and the PDF is `paper/EurekaLab-Young2026.pdf`. The paper reports no empirical performance numbers, and the repository does not name an earlier paper that this code implements.

## The problem

An agent that does science by writing and running experiments needs somewhere accountable to run them. Three problems come up:

| Problem | What goes wrong |
|---------|-----------------|
| Cost | The agent spends more compute than intended. |
| Reproducibility | Nobody can later tell what code produced a result. |
| Reward hacking | An agent rewarded for a good score learns to fake the score instead of earning it, for example by returning a perfect value without computing anything (see Amodei et al., 2016, *Concrete Problems in AI Safety*, arXiv:1606.06565). |

## What the code does about them

- **Cost.** `CostEstimator` predicts a cost from the request's timeout and memory limit, and `PolicyEngine` refuses a run whose estimate is over the request's budget or the sandbox's total limit. Costs are in arbitrary units. Cost is estimated before the run; it is not enforced while the run is in progress (the only runtime limits are a wall-clock timeout and a CPU-time limit).
- **Reproducibility.** `GitRepo` commits the code and the output of each run to a Git repository made for that run. There is one repository per run, and `Sandbox` does not merge them.
- **Reward hacking.** `Auditor.cross_validate` flags results with identical output hashes and metric values outside 1.5 times the interquartile range. `Auditor.verify` flags a result with two or more metrics exactly 0 or 1, but only when the caller sets `metrics`.

## What was measured

Only the unit tests in `tests/` (budget, provenance, reward-hacking, packaging) have been run. No real agent workload, no comparison with other sandboxes and no performance overhead has been measured. The paper's earlier text described features the code does not have (interpreter-level tracing, cgroups, automatic rollback, an `eurekagent` import name); those are not built. See [Architecture](architecture.md#what-it-does-not-do) for the limits of what is.
