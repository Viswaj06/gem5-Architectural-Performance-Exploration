# Architectural Exploration of Cache and Branch Prediction Trade-offs Using Cycle-Accurate Simulation

## 1. Project Overview
This repository presents a systematic, cycle-accurate microarchitectural exploration using **gem5 (v25.1.0.0)** on Ubuntu Linux (`X86ISA`). It investigates how cache hierarchy parameters (L1/L2 capacity, L1 associativity), CPU pipeline microarchitecture (in-order `MinorCPU` vs. out-of-order `O3CPU`), and branch behavior interact across compute-bound, branch-intensive, and memory-intensive C workloads.

---

## 2. Problem Statement
Modern processor performance is constrained by two fundamental bottlenecks:
1. **Memory Wall**: High-latency DRAM accesses stall pipelines when working sets exceed L1/L2 cache capacity or suffer from conflict misses.
2. **Control Hazards**: Unpredictable conditional branches flush speculative pipelines and limit instruction-level parallelism (ILP).

Understanding how cache sizing, associativity, and out-of-order speculative execution trade off across different workload classes requires cycle-accurate simulation rather than analytical estimates alone.

---

## 3. Objectives
- Evaluate the impact of **L1/L2 cache capacity** (`8 KB`–`128 KB` L1, `64 KB`–`1024 KB` L2) on IPC and miss rates under random-access memory pressure.
- Quantify the effect of **L1 set associativity** (`1-way`, `2-way`, `4-way`, `8-way`) on conflict misses and IPC.
- Compare **in-order (`MinorCPU`)** vs. **out-of-order (`O3CPU`)** execution across compute, branch, and memory workloads.
- Analyze the **combined design space** of cache size (`Small` vs. `Large`) × CPU model (`MinorCPU` vs. `O3CPU`).
- Extract reproducible metrics and visualizations directly from raw gem5 `stats.txt` and `config.json` outputs.

---

## 4. Introduction to gem5
**gem5** is an open-source, modular, cycle-accurate computer architecture simulator supporting multiple ISAs (`X86`, `ARM`, `RISC-V`, etc.) and CPU models (`AtomicSimpleCPU`, `TimingSimpleCPU`, `MinorCPU`, `O3CPU`). This project uses **gem5 v25.1.0.0** (`build/X86/gem5.opt`) in **Syscall Emulation (SE)** mode, which executes user-space Linux binaries directly while modeling timing-accurate caches, buses, DRAM controllers, and CPU pipelines.

---

## 5. Simulation Methodology
- **ISA & Mode**: `X86ISA`, Syscall Emulation (`full_system = False`), `timing` memory mode.
- **Clocking**: `2 GHz` CPU clock (`500` ticks), `1 GHz` system clock (`1000` ticks).
- **Memory Subsystem**: `DDR3_1600_8x8` behind `MemCtrl` (512 MB), 64-byte cache lines, `L2XBar` and `SystemXBar`.
- **Reproducibility**: All 27 valid raw simulation outputs (`stats.txt`, `config.ini`, `config.json`) are archived in [`results/raw_stats/`](results/raw_stats/), and metrics are extracted via [`scripts/extract_stats.py`](scripts/extract_stats.py). Detailed methodology is documented in [`documentation/methodology.md`](documentation/methodology.md).

---

## 6. CPU Models and ISA Used
- **ISA**: `X86ISA` (x86-64 Linux ELF binaries).
- **`BaseMinorCPU`**: Four-stage in-order pipeline; sensitive to cache stalls and unable to overlap independent instructions across long-latency misses.
- **`BaseO3CPU`**: Out-of-order superscalar pipeline with register renaming, reorder buffer, and speculative execution; hides cache latency and exploits ILP, while exposing branch misprediction penalties.

---

## 7. Cache Parameters Investigated
- **Case 1 — Capacity Sweep** (`MinorCPU`, 2-way L1, 8-way L2):
  - L1I = L1D ∈ `{8 KB, 16 KB, 32 KB, 64 KB, 128 KB, 256 KB*}` paired with L2 ∈ `{64 KB, 128 KB, 256 KB, 512 KB, 1024 KB, 1024 KB*}`.
  - *Note: `256 KB` (`m5out_256KB`) truncated at `4.15M` instructions and is flagged as incomplete.*
- **Case 2 — Associativity Sweep** (`MinorCPU`, 32 KB L1, 256 KB 8-way L2):
  - L1 associativity ∈ `{1-way, 2-way, 4-way, 8-way}`.
- **Case 4 — Combined Cache × CPU Matrix**:
  - `Small` (`16 KB` L1 / `128 KB` L2) vs. `Large` (`64 KB` L1 / `512 KB` L2) on both `MinorCPU` and `O3CPU`.

---

## 8. Branch Prediction Algorithms Investigated
- **Completed**: All 27 archived runs configure `BranchPredictor` with **`TournamentBP`** (`conditionalBranchPred = TournamentBP`). On `O3CPU`, `TournamentBP` recorded `37,524,139` lookups and `567,337` mispredictions (`1.5119%` total lookup misprediction rate; `2.6976%` conditional misprediction rate) on the `branch` workload.
- **Pending / Missing**: Multi-algorithm comparison across `LocalBP`, `BiModeBP`, and `LTAGE` on `O3CPU` has **not yet been executed** (`m5out_static` was found to have an identical `TournamentBP` + `MinorCPU` configuration to `m5out_minor`). Reproduction configs for these predictors are provided in [`configs/branch_configs/se_branch_sweep.py`](configs/branch_configs/se_branch_sweep.py).

---

## 9. Workloads Used
- [`workloads/cache_workloads/mem.c`](workloads/cache_workloads/mem.c): ~20 MB heap array (`5,242,880` ints) with random indexing (`rand() % size`) to destroy spatial locality (`86,066,940` dynamic instructions).
- [`workloads/cache_workloads/mem_sequential.c`](workloads/cache_workloads/mem_sequential.c): 1M-element stack array with sequential initialization and summation (`15,102,419` dynamic instructions).
- [`workloads/cache_workloads/cache_test.c`](workloads/cache_workloads/cache_test.c): 10,000-element sequential array write + sum *(pending simulation)*.
- [`workloads/branch_workloads/branch.c`](workloads/branch_workloads/branch.c): 1M-iteration loop with `if (rand() % 2)` unpredictable branching (`67,565,061` dynamic instructions).
- [`workloads/compute_workloads/compute.c`](workloads/compute_workloads/compute.c): 1M-iteration floating-point multiplication loop (`7,098,097` dynamic instructions).

---

## 10. Performance Metrics
Extracted into [`results/extracted_metrics/all_metrics.csv`](results/extracted_metrics/all_metrics.csv) and [`all_metrics.json`](results/extracted_metrics/all_metrics.json):
- **Throughput**: Instructions Per Cycle (`IPC`), Cycles Per Instruction (`CPI`), Simulated Cycles, Dynamic Instructions.
- **Cache Hierarchy**: L1 Instruction Miss Rate, L1 Data Miss Rate, L2 Cache Miss Rate.
- **Branch Prediction** (`O3CPU`): Total BP Lookups, Conditional Predictions, Branch Mispredictions, Misprediction Rate.

---

## 11. Experimental Results

### Case 1: Cache Size Sweep (`MinorCPU`, `mem` random, `86,066,940` insts)
| L1I/L1D | L2 | Cycles | IPC | CPI | L1D Miss Rate | L1I Miss Rate | L2 Miss Rate |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 KB | 64 KB | 552,384,990 | 0.155810 | 6.418086 | 2.3477% | 0.0067% | 98.2991% |
| 16 KB | 128 KB | 549,423,804 | 0.156649 | 6.383680 | 2.3391% | 0.0055% | 97.1689% |
| 32 KB | 256 KB | 543,606,412 | 0.158326 | 6.316089 | 2.3293% | 0.0049% | 94.5226% |
| 64 KB | 512 KB | 531,874,340 | 0.161818 | 6.179775 | 2.3115% | 0.0045% | 89.0659% |
| 128 KB | 1024 KB | 508,445,602 | 0.169275 | 5.907560 | 2.2777% | 0.0044% | 77.8004% |

### Case 2: L1 Associativity Sweep (`MinorCPU`, 32 KB L1, `mem` sequential, `15,102,419` insts)
| Associativity | Cycles | IPC | CPI | L1D Miss Rate | L1I Miss Rate | L2 Miss Rate |
|---:|---:|---:|---:|---:|---:|---:|
| 1-way | 68,167,486 | 0.221549 | 4.513680 | 1.6866% | 0.0234% | 95.6497% |
| 2-way | 67,957,064 | 0.222235 | 4.499747 | 1.6311% | 0.0218% | 99.6390% |
| 4-way | 67,951,566 | 0.222253 | 4.499383 | 1.6306% | 0.0211% | 99.7261% |
| 8-way | 67,954,798 | 0.222242 | 4.499597 | 1.6305% | 0.0207% | 99.7655% |

### Case 5: CPU Model Comparison Across Workloads (32 KB L1 / 256 KB L2, `TournamentBP`)
| Workload | MinorCPU IPC | O3CPU IPC | Speedup | O3 BP Lookups | O3 BP Mispredictions | O3 Mispred Rate |
|---|---:|---:|---:|---:|---:|---:|
| `compute` | 0.239156 | 0.685999 | 2.87× | 1,036,636 | 2,684 | 0.2589% |
| `branch` | 0.305021 | 0.627753 | 2.06× | 37,524,139 | 567,337 | 1.5119% |
| `mem` (seq) | 0.222235 | 0.393233 | 1.77× | 2,060,266 | 2,646 | 0.1284% |

---

## 12. Graphs and Observations
All graphs are generated from actual extracted metrics via [`scripts/plot_results.py`](scripts/plot_results.py):

- **IPC vs. L1/L2 Cache Size**  
  ![IPC vs Cache Size](results/graphs/ipc_vs_cache_size.png)
- **Cache Miss Rates vs. Cache Size**  
  ![Cache Miss Rate vs Size](results/graphs/cache_miss_rate_vs_size.png)
- **L1 Associativity Sweep**  
  ![Associativity Sweep](results/graphs/associativity_sweep.png)
- **IPC Comparison Across Workloads (`MinorCPU` vs. `O3CPU`)**  
  ![IPC Across Workloads](results/graphs/ipc_across_workloads.png)
- **Combined Cache Size × CPU Model Matrix (Case 4)**  
  ![Case 4 Matrix](results/graphs/case4_cache_cpu_matrix.png)
- **O3CPU `TournamentBP` Branch Misprediction Rates**  
  ![Branch Misprediction O3](results/graphs/branch_misprediction_o3.png)

See [`documentation/observations.md`](documentation/observations.md) for detailed findings and incomplete-experiment notes.

---

## 13. Conclusions
1. **L2 Cache Capacity Drives Random-Access Gains**: Under a 20 MB random-access footprint, increasing L1/L2 size from `8 KB/64 KB` to `128 KB/1024 KB` improves IPC by **8.64%**, primarily by cutting L2 miss rate from `98.30%` to `77.80%`.
2. **2-Way Associativity Suffices for Sequential Streaming**: Moving from 1-way to 2-way eliminates most conflict misses (`1.6866%` → `1.6311%` L1D miss rate), with negligible benefit at 4-way or 8-way.
3. **Out-of-Order Execution Dominates Over Cache Scaling for Compute & Branch Workloads**: `O3CPU` delivers **1.77×–2.87×** higher IPC than `MinorCPU` across all workloads, while quadrupling cache capacity (`16 KB/128 KB` → `64 KB/512 KB`) yields `<0.2%` IPC change on `branch` and sequential `mem`.
4. **Future Work**: Complete the `256 KB` cache run, simulate `cache_test.c`, and run the multi-predictor (`LocalBP`, `BiModeBP`, `LTAGE`) comparison on `O3CPU`.

---

## 14. Instructions to Reproduce Experiments
```bash
# 1. Re-extract metrics and regenerate all graphs from archived raw_stats
python3 scripts/extract_stats.py
python3 scripts/plot_results.py

# 2. (Optional) Re-run simulations or execute pending branch predictor sweeps with gem5
GEM5_DIR=/path/to/gem5 ./scripts/run_simulation.sh
```
