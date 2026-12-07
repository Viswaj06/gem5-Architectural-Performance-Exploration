#!/usr/bin/env bash
# Reproducible gem5 SE-mode simulation runner for cache and branch experiments.
# Usage: GEM5_DIR=/path/to/gem5 ./scripts/run_simulation.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GEM5_DIR="${GEM5_DIR:-/home/mosnagi-viswaj/Desktop/gem5/gem5}"
GEM5_BIN="${GEM5_BIN:-$GEM5_DIR/build/X86/gem5.opt}"
BIN_DIR="$REPO_ROOT/workloads/bin"

if [[ ! -x "$GEM5_BIN" ]]; then
  echo "Error: gem5 binary not found at $GEM5_BIN" >&2
  exit 1
fi

mkdir -p "$BIN_DIR"

echo "[1/3] Compiling C workloads..."
gcc -O2 "$REPO_ROOT/workloads/cache_workloads/mem.c" -o "$BIN_DIR/mem"
gcc -O2 "$REPO_ROOT/workloads/cache_workloads/mem_sequential.c" -o "$BIN_DIR/mem_sequential"
gcc -O2 "$REPO_ROOT/workloads/cache_workloads/cache_test.c" -o "$BIN_DIR/cache_test"
gcc -O2 "$REPO_ROOT/workloads/branch_workloads/branch.c" -o "$BIN_DIR/branch"
gcc -O2 "$REPO_ROOT/workloads/compute_workloads/compute.c" -o "$BIN_DIR/compute"

echo "[2/3] Running Case 1 (Cache Size Sweep: 8KB - 256KB)..."
for sz in 8 16 32 64 128 256; do
  l2_sz=$((sz * 8))
  if (( l2_sz > 1024 )); then l2_sz=1024; fi
  "$GEM5_BIN" -d "$REPO_ROOT/results/raw_stats/rerun_${sz}KB" \
    "$REPO_ROOT/configs/cache_configs/se_cache_sweep.py" \
    --cmd "$BIN_DIR/mem" --cpu-type minor \
    --l1-size "${sz}kB" --l1-assoc 2 --l2-size "${l2_sz}kB" --l2-assoc 8
done

echo "[3/3] Running Branch Predictor Comparison (Pending Multi-BP Sweep on O3CPU)..."
for bp in TournamentBP LocalBP BiModeBP LTAGE; do
  "$GEM5_BIN" -d "$REPO_ROOT/results/raw_stats/rerun_o3_${bp}" \
    "$REPO_ROOT/configs/branch_configs/se_branch_sweep.py" \
    --cmd "$BIN_DIR/branch" --cpu-type o3 --bp-type "$bp"
done

echo "Done. Run python3 scripts/extract_stats.py && python3 scripts/plot_results.py to update metrics and plots."
