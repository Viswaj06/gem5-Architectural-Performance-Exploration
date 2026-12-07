# Key Observations & Data Integrity Notes

## Architectural Observations
1. **L2 Capacity Dominates Random-Access Memory Performance**: For the 20 MB random-access `mem` workload, L1D miss rate remains near ~2.3% across 8 KB–128 KB, while L2 miss rate drops from `98.30%` (64 KB L2) to `77.80%` (1024 KB L2), yielding an 8.64% IPC gain.
2. **2-Way Associativity Captures Nearly All Conflict-Miss Benefit**: Sequential array access (`mem_sequential`) benefits from 1-way -> 2-way (`1.6866%` -> `1.6311%` L1D miss rate), with negligible change at 4-way or 8-way.
3. **Out-of-Order Execution Outweighs Cache Sizing on Compute & Branch Workloads**: In Case 4, switching `MinorCPU` -> `O3CPU` doubles `branch` IPC (`0.305` -> `0.628`) and boosts `mem` IPC by ~1.77× (`0.222` -> `0.394`), whereas quadrupling cache size (`16 KB/128 KB` -> `64 KB/512 KB`) changes IPC by less than 0.2% for those workloads.
4. **Speculative Execution Slightly Increases L1D Miss Rate**: On `mem` (seq), `O3CPU` exhibits a slightly higher L1D miss rate (`1.84%`) than `MinorCPU` (`1.63%`) due to speculative memory accesses, yet still achieves 1.77× higher IPC by hiding memory latency.

## Data Integrity & Incomplete Experiments
- **`m5out_256KB` is Truncated**: It simulated only `4,151,617` instructions (26.77 host seconds) instead of the full `86,066,940` instructions, so its `0.247114` IPC reflects startup/initialization behavior and is excluded from the Case 1 trend line.
- **`m5out` (Apr 15) is Empty**: `stats.txt` was 0 bytes and was excluded.
- **No Multi-Predictor Runs Yet**: All 27 valid `config.json` files use `TournamentBP`. `m5out_static` has the exact same configuration as `m5out_minor`. `LocalBP`, `BiModeBP`, and `LTAGE` runs are pending.
- **`MinorCPU` Branch Stats**: `BaseMinorCPU` reports `0` for `branchPred.lookups_0::total` and `mispredicted_0::total` in `stats.txt` (it records `executeStats0.numBranches = 17,519,804` on `branch`).
- **`cache_test.c`**: Compiled binary existed, but no simulation output directory was generated.
