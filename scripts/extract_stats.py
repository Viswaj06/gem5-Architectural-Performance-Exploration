#!/usr/bin/env python3
"""
Extract architectural performance metrics from gem5 stats.txt and config.json
across all experiment directories in results/raw_stats/ and write CSV + JSON
summaries to results/extracted_metrics/.
"""

import csv
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_STATS_DIR = REPO_ROOT / "results" / "raw_stats"
OUT_DIR = REPO_ROOT / "results" / "extracted_metrics"


EXPERIMENT_GROUPS = {
    "m5out_8KB": ("case_1_cache_size", "L1=8KB, L2=64KB, MinorCPU, mem (random)"),
    "m5out_16KB": ("case_1_cache_size", "L1=16KB, L2=128KB, MinorCPU, mem (random)"),
    "m5out_32KB": ("case_1_cache_size", "L1=32KB, L2=256KB, MinorCPU, mem (random)"),
    "m5out_64KB": ("case_1_cache_size", "L1=64KB, L2=512KB, MinorCPU, mem (random)"),
    "m5out_128KB": ("case_1_cache_size", "L1=128KB, L2=1024KB, MinorCPU, mem (random)"),
    "m5out_256KB": ("case_1_cache_size_incomplete", "L1=256KB, L2=1024KB, MinorCPU, mem (TRUNCATED at 4.15M insts)"),
    "m5out_assoc1": ("case_2_associativity", "L1=32KB 1-way, L2=256KB, MinorCPU, mem (seq)"),
    "m5out_assoc2": ("case_2_associativity", "L1=32KB 2-way, L2=256KB, MinorCPU, mem (seq)"),
    "m5out_assoc4": ("case_2_associativity", "L1=32KB 4-way, L2=256KB, MinorCPU, mem (seq)"),
    "m5out_assoc8": ("case_2_associativity", "L1=32KB 8-way, L2=256KB, MinorCPU, mem (seq)"),
    "m5out_minor": ("case_3_branch_cpu", "MinorCPU, L1=32KB, TournamentBP, branch"),
    "m5out_o3": ("case_3_branch_cpu", "O3CPU, L1=32KB, TournamentBP, branch"),
    "m5out_static": ("case_3_branch_cpu_duplicate", "MinorCPU, L1=32KB, TournamentBP, branch (identical config to m5out_minor)"),
    "m5out_branch_minor": ("case_5_workload_cpu", "MinorCPU, L1=32KB, TournamentBP, branch"),
    "m5out_branch_o3": ("case_5_workload_cpu", "O3CPU, L1=32KB, TournamentBP, branch"),
    "m5out_compute_minor": ("case_5_workload_cpu", "MinorCPU, L1=32KB, TournamentBP, compute"),
    "m5out_compute_o3": ("case_5_workload_cpu", "O3CPU, L1=32KB, TournamentBP, compute"),
    "m5out_mem_minor": ("case_5_workload_cpu", "MinorCPU, L1=32KB, TournamentBP, mem (seq)"),
    "m5out_mem_o3": ("case_5_workload_cpu", "O3CPU, L1=32KB, TournamentBP, mem (seq)"),
    "m5out_case_4_A_branch": ("case_4_combined", "Small (L1=16KB/L2=128KB) + MinorCPU, branch"),
    "m5out_case_4_A_mem": ("case_4_combined", "Small (L1=16KB/L2=128KB) + MinorCPU, mem (seq)"),
    "m5out_case_4_B_branch": ("case_4_combined", "Small (L1=16KB/L2=128KB) + O3CPU, branch"),
    "m5out_case_4_B_mem": ("case_4_combined", "Small (L1=16KB/L2=128KB) + O3CPU, mem (seq)"),
    "m5out_case_4_C_branch": ("case_4_combined", "Large (L1=64KB/L2=512KB) + MinorCPU, branch"),
    "m5out_case_4_C_mem": ("case_4_combined", "Large (L1=64KB/L2=512KB) + MinorCPU, mem (seq)"),
    "m5out_case_4_D_branch": ("case_4_combined", "Large (L1=64KB/L2=512KB) + O3CPU, branch"),
    "m5out_case_4_D_mem": ("case_4_combined", "Large (L1=64KB/L2=512KB) + O3CPU, mem (seq)"),
}


def parse_stats_file(stats_path: Path) -> dict[str, str]:
    stats: dict[str, str] = {}
    with stats_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("---") or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                stats[parts[0]] = parts[1]
    return stats


def safe_float(val: str | None) -> float | None:
    if val is None or val in ("nan", "inf", "-inf", "-"):
        return None
    try:
        return float(val)
    except ValueError:
        return None


def safe_int(val: str | None) -> int | None:
    if val is None or val == "-":
        return None
    try:
        return int(float(val))
    except ValueError:
        return None


def extract_one(exp_dir: Path) -> dict:
    cfg = json.loads((exp_dir / "config.json").read_text(encoding="utf-8"))
    stats = parse_stats_file(exp_dir / "stats.txt")

    sys_cfg = cfg.get("system", {})
    cpu = sys_cfg.get("cpu", [{}])[0]
    dcache = cpu.get("dcache", {})
    icache = cpu.get("icache", {})
    l2 = sys_cfg.get("l2", {})
    bp = cpu.get("branchPred", {})
    cbp = bp.get("conditionalBranchPred", {})
    wl = cpu.get("workload", [{}])[0]

    workload_bin = Path(wl.get("executable", "unknown")).name
    bp_lookups = safe_int(stats.get("system.cpu.branchPred.lookups_0::total"))
    bp_cond_pred = safe_int(stats.get("system.cpu.branchPred.condPredicted"))
    bp_mispred = safe_int(stats.get("system.cpu.branchPred.mispredicted_0::total"))
    if bp_mispred is None:
        bp_mispred = safe_int(stats.get("system.cpu.branchPred.condIncorrect"))

    bp_mispred_rate = None
    if bp_lookups and bp_lookups > 0 and bp_mispred is not None:
        bp_mispred_rate = round(bp_mispred / bp_lookups, 6)

    bp_cond_mispred_rate = None
    if bp_cond_pred and bp_cond_pred > 0 and bp_mispred is not None:
        bp_cond_mispred_rate = round(bp_mispred / bp_cond_pred, 6)

    sim_insts = safe_int(stats.get("simInsts"))
    group, notes = EXPERIMENT_GROUPS.get(exp_dir.name, ("other", ""))

    return {
        "experiment": exp_dir.name,
        "group": group,
        "workload": workload_bin,
        "cpu_model": cpu.get("type", "unknown").replace("Base", ""),
        "branch_predictor": cbp.get("type", "unknown") if isinstance(cbp, dict) else str(cbp),
        "l1i_size_kb": (icache.get("size", 0) // 1024),
        "l1d_size_kb": (dcache.get("size", 0) // 1024),
        "l1_assoc": dcache.get("assoc"),
        "l2_size_kb": (l2.get("size", 0) // 1024) if l2 else None,
        "l2_assoc": l2.get("assoc") if l2 else None,
        "sim_insts": sim_insts,
        "sim_cycles": safe_int(stats.get("system.cpu.numCycles")),
        "sim_seconds": safe_float(stats.get("simSeconds")),
        "ipc": safe_float(stats.get("system.cpu.ipc")),
        "cpi": safe_float(stats.get("system.cpu.cpi")),
        "l1i_miss_rate": safe_float(stats.get("system.cpu.icache.overallMissRate::total")),
        "l1d_miss_rate": safe_float(stats.get("system.cpu.dcache.overallMissRate::total")),
        "l2_miss_rate": safe_float(stats.get("system.l2.overallMissRate::total")),
        "bp_lookups": bp_lookups,
        "bp_cond_predicted": bp_cond_pred,
        "bp_mispredictions": bp_mispred,
        "bp_mispred_rate_total": bp_mispred_rate,
        "bp_mispred_rate_cond": bp_cond_mispred_rate,
        "notes": notes,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for exp_dir in sorted(RAW_STATS_DIR.iterdir()):
        if exp_dir.is_dir() and (exp_dir / "stats.txt").exists() and (exp_dir / "config.json").exists():
            rows.append(extract_one(exp_dir))

    if not rows:
        raise SystemExit("No experiment directories found in results/raw_stats/")

    csv_path = OUT_DIR / "all_metrics.csv"
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    json_path = OUT_DIR / "all_metrics.json"
    json_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted {len(rows)} experiments -> {csv_path} and {json_path}")


if __name__ == "__main__":
    main()
