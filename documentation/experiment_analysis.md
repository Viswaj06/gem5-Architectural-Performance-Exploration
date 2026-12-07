# Experiment Analysis

## 1. Case 1: L1 & L2 Cache Size Sweep (`MinorCPU`, `mem` random)
| Config | L1I / L1D | L2 | Insts | Cycles | IPC | CPI | L1D Miss Rate | L1I Miss Rate | L2 Miss Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `m5out_8KB` | 8 KB | 64 KB | 86,066,940 | 552,384,990 | 0.155810 | 6.418086 | 2.3477% | 0.0067% | 98.2991% |
| `m5out_16KB` | 16 KB | 128 KB | 86,066,940 | 549,423,804 | 0.156649 | 6.383680 | 2.3391% | 0.0055% | 97.1689% |
| `m5out_32KB` | 32 KB | 256 KB | 86,066,940 | 543,606,412 | 0.158326 | 6.316089 | 2.3293% | 0.0049% | 94.5226% |
| `m5out_64KB` | 64 KB | 512 KB | 86,066,940 | 531,874,340 | 0.161818 | 6.179775 | 2.3115% | 0.0045% | 89.0659% |
| `m5out_128KB` | 128 KB | 1024 KB | 86,066,940 | 508,445,602 | 0.169275 | 5.907560 | 2.2777% | 0.0044% | 77.8004% |
| `m5out_256KB` *(incomplete)* | 256 KB | 1024 KB | 4,151,617 | 16,800,441 | 0.247114 | 4.046722 | 1.8156% | 0.0872% | 99.9961% |

**Analysis**: Scaling L1 from 8 KB to 128 KB (and L2 from 64 KB to 1024 KB) improves IPC monotonically by **+8.64%** (`0.155810` -> `0.169275`). Because the ~20 MB random-access working set far exceeds L1 capacity, L1D miss rate improves only modestly (`2.3477%` -> `2.2777%`), whereas L2 miss rate drops sharply from `98.30%` to `77.80%` at 1024 KB, driving most of the cycle reduction.

## 2. Case 2: L1 Cache Associativity Sweep (`MinorCPU`, 32 KB L1, `mem` sequential)
| Config | L1 Assoc | Insts | Cycles | IPC | CPI | L1D Miss Rate | L1I Miss Rate | L2 Miss Rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `m5out_assoc1` | 1-way | 15,102,419 | 68,167,486 | 0.221549 | 4.513680 | 1.6866% | 0.0234% | 95.6497% |
| `m5out_assoc2` | 2-way | 15,102,419 | 67,957,064 | 0.222235 | 4.499747 | 1.6311% | 0.0218% | 99.6390% |
| `m5out_assoc4` | 4-way | 15,102,419 | 67,951,566 | 0.222253 | 4.499383 | 1.6306% | 0.0211% | 99.7261% |
| `m5out_assoc8` | 8-way | 15,102,419 | 67,954,798 | 0.222242 | 4.499597 | 1.6305% | 0.0207% | 99.7655% |

**Analysis**: Moving from direct-mapped (1-way) to 2-way reduces L1D miss rate from `1.6866%` to `1.6311%` and cuts ~210k cycles. Beyond 2-way (4-way and 8-way), sequential streaming accesses show virtually zero conflict-miss reduction (`1.6306%` and `1.6305%`), demonstrating diminishing returns.

## 3. Case 3 & Case 5: CPU Model & Workload Sensitivity (32 KB L1 / 256 KB L2, `TournamentBP`)
| Workload | MinorCPU IPC | O3CPU IPC | O3 Speedup | O3 BP Lookups | O3 BP Mispredicts | O3 Mispred Rate (Total / Cond) |
|---|---:|---:|---:|---:|---:|---|
| `compute` (`7.10M` insts) | 0.239156 | 0.685999 | 2.87× | 1,036,636 | 2,684 | 0.2589% / 0.2602% |
| `branch` (`67.57M` insts) | 0.305021 | 0.627753 | 2.06× | 37,524,139 | 567,337 | 1.5119% / 2.6976% |
| `mem` seq (`15.10M` insts) | 0.222235 | 0.393233 | 1.77× | 2,060,266 | 2,646 | 0.1284% / 0.1288% |

## 4. Case 4: Combined Cache Size × CPU Model Matrix
| Case | Cache Config | CPU | `branch` IPC | `mem` (seq) IPC | `mem` L1D Miss Rate |
|---|---|---|---:|---:|---:|
| A | Small (16 KB / 128 KB) | MinorCPU | 0.305001 | 0.222152 | 1.6337% |
| B | Small (16 KB / 128 KB) | O3CPU | 0.627715 | 0.392983 | 1.8474% |
| C | Large (64 KB / 512 KB) | MinorCPU | 0.305027 | 0.222341 | 1.6294% |
| D | Large (64 KB / 512 KB) | O3CPU | 0.627762 | 0.393739 | 1.8368% |
