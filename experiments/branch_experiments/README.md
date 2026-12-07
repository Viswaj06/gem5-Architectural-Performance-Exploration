# Branch Prediction Experiments

## Completed Runs
All completed branch-oriented runs evaluate `TournamentBP` across `BaseMinorCPU` and `BaseO3CPU`:
- `m5out_minor` / `m5out_branch_minor` / `m5out_static`: `BaseMinorCPU`, `TournamentBP`, `branch` (`67,565,061` insts, IPC `0.305021`). Note: `MinorCPU` does not populate `branchPred.lookups_0::total` or `mispredicted_0::total` in `stats.txt`.
- `m5out_o3` / `m5out_branch_o3`: `BaseO3CPU`, `TournamentBP`, `branch` (`67,565,061` insts, IPC `0.627753`, `37,524,139` BP lookups, `567,337` mispredictions, `1.5119%` total misprediction rate).

## Missing Branch Predictor Experiments
- Multi-algorithm predictor comparison (`LocalBP`, `BiModeBP`, `LTAGE`, `StaticBP`) on `BaseO3CPU` has **not yet been executed**; `m5out_static` has an identical `config.json` to `m5out_minor` (`TournamentBP`).
- Use `scripts/run_simulation.sh` and `configs/branch_configs/se_branch_sweep.py` to run the multi-predictor sweep.
