# Combined Cache & CPU Architecture Experiments

## Case 4: Cache Size × CPU Model Matrix
Evaluates `Small` (L1 16 KB / L2 128 KB) vs. `Large` (L1 64 KB / L2 512 KB) across `BaseMinorCPU` and `BaseO3CPU` for `branch` and sequential `mem`:
- `m5out_case_4_A_branch` / `m5out_case_4_A_mem`: Small + MinorCPU
- `m5out_case_4_B_branch` / `m5out_case_4_B_mem`: Small + O3CPU
- `m5out_case_4_C_branch` / `m5out_case_4_C_mem`: Large + MinorCPU
- `m5out_case_4_D_branch` / `m5out_case_4_D_mem`: Large + O3CPU

## Case 5: Workload Sensitivity (`MinorCPU` vs. `O3CPU` at 32 KB L1 / 256 KB L2)
- `m5out_compute_minor` vs. `m5out_compute_o3`: `compute` (`7,098,097` insts) — `2.87x` O3 speedup
- `m5out_branch_minor` vs. `m5out_branch_o3`: `branch` (`67,565,061` insts) — `2.06x` O3 speedup
- `m5out_mem_minor` vs. `m5out_mem_o3`: `mem` sequential (`15,102,419` insts) — `1.77x` O3 speedup
