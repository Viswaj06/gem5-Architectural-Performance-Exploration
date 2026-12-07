# Cache Experiments

This folder documents the cache hierarchy experiments extracted from `results/raw_stats/`:

## Case 1: L1 & L2 Cache Size Sweep (`BaseMinorCPU`, `mem` random-access)
- `m5out_8KB`: L1I/L1D = 8 KB (2-way), L2 = 64 KB (8-way) — Complete (`86,066,940` insts, IPC `0.155810`)
- `m5out_16KB`: L1I/L1D = 16 KB (2-way), L2 = 128 KB (8-way) — Complete (`86,066,940` insts, IPC `0.156649`)
- `m5out_32KB`: L1I/L1D = 32 KB (2-way), L2 = 256 KB (8-way) — Complete (`86,066,940` insts, IPC `0.158326`)
- `m5out_64KB`: L1I/L1D = 64 KB (2-way), L2 = 512 KB (8-way) — Complete (`86,066,940` insts, IPC `0.161818`)
- `m5out_128KB`: L1I/L1D = 128 KB (2-way), L2 = 1024 KB (8-way) — Complete (`86,066,940` insts, IPC `0.169275`)
- `m5out_256KB`: L1I/L1D = 256 KB (2-way), L2 = 1024 KB (8-way) — **Incomplete / Truncated** (`4,151,617` insts)

## Case 2: L1 Cache Associativity Sweep (`BaseMinorCPU`, `mem` sequential, `15,102,419` insts)
- `m5out_assoc1`: 32 KB, 1-way — IPC `0.221549`, L1D miss rate `1.6866%`
- `m5out_assoc2`: 32 KB, 2-way — IPC `0.222235`, L1D miss rate `1.6311%`
- `m5out_assoc4`: 32 KB, 4-way — IPC `0.222253`, L1D miss rate `1.6306%`
- `m5out_assoc8`: 32 KB, 8-way — IPC `0.222242`, L1D miss rate `1.6305%`

## Missing Cache Experiments
- Complete `256KB` cache size run (`86.07M` instructions).
- Simulation of `workloads/cache_workloads/cache_test.c`.
