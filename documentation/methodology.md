# Simulation Methodology

## 1. Simulation Environment
- **Simulator**: gem5 v25.1.0.0 (`build/X86/gem5.opt`, compiled from tag `v25.1.0.0`, commit `7a2b0e413d`)
- **Host OS**: Ubuntu Linux (x86-64)
- **Simulation Mode**: Syscall Emulation (SE) mode (`full_system = False`)
- **Target ISA**: `X86ISA`

## 2. System & Microarchitecture Baseline
Extracted directly from `results/raw_stats/*/config.json`:
- **CPU Clock**: 2 GHz (`cpu_clk_domain.clock = 500` ticks at `1e12` ticks/sec)
- **System Clock**: 1 GHz (`clk_domain.clock = 1000` ticks)
- **Memory Mode**: `timing`
- **Main Memory**: `MemCtrl` with `DDR3_1600_8x8` (512 MB address range)
- **Cache Line Size**: 64 bytes
- **CPU Models**:
  - `BaseMinorCPU`: In-order pipelined processor model
  - `BaseO3CPU`: Out-of-order superscalar processor model
- **Branch Predictor**: `BranchPredictor` with `TournamentBP` as `conditionalBranchPred`

## 3. Workloads
| Workload | Source | Access / Control Pattern | Dynamic Instructions (gem5) |
|---|---|---|---|
| `mem` (random) | `workloads/cache_workloads/mem.c` | ~20 MB heap array (`5*1024*1024` ints), random indexing `rand() % size` | `86,066,940` |
| `mem` (sequential) | `workloads/cache_workloads/mem_sequential.c` | 1M-element stack array, sequential write + sum | `15,102,419` |
| `cache_test` | `workloads/cache_workloads/cache_test.c` | 10k-element sequential array write + sum | *Not yet simulated* |
| `branch` | `workloads/branch_workloads/branch.c` | 1M-iteration loop with `if (rand() % 2)` unpredictable branch | `67,565,061` |
| `compute` | `workloads/compute_workloads/compute.c` | 1M-iteration FP multiplication loop (`x = x * 1.000001`) | `7,098,097` |

## 4. Extracted Metrics
All metrics are parsed programmatically by `scripts/extract_stats.py` from `stats.txt` and `config.json`:
- `simInsts`, `system.cpu.numCycles`, `simSeconds`
- `system.cpu.ipc`, `system.cpu.cpi`
- `system.cpu.icache.overallMissRate::total`
- `system.cpu.dcache.overallMissRate::total`
- `system.l2.overallMissRate::total`
- `system.cpu.branchPred.lookups_0::total`, `system.cpu.branchPred.condPredicted`, `system.cpu.branchPred.mispredicted_0::total`
