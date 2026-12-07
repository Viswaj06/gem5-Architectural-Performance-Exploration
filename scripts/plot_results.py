#!/usr/bin/env python3
"""
Generate publication-quality matplotlib graphs from results/extracted_metrics/all_metrics.json.
Only plots verified, complete experimental runs; truncated/incomplete runs are excluded
from trend lines and noted explicitly.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent
METRICS_JSON = REPO_ROOT / "results" / "extracted_metrics" / "all_metrics.json"
GRAPHS_DIR = REPO_ROOT / "results" / "graphs"


def load_metrics() -> dict[str, dict]:
    rows = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    return {r["experiment"]: r for r in rows}


def style_axes(ax: plt.Axes) -> None:
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_ipc_vs_cache_size(data: dict[str, dict]) -> None:
    keys = ["m5out_8KB", "m5out_16KB", "m5out_32KB", "m5out_64KB", "m5out_128KB"]
    sizes = [data[k]["l1d_size_kb"] for k in keys]
    ipcs = [data[k]["ipc"] for k in keys]

    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    ax.plot(sizes, ipcs, marker="o", linewidth=2.2, markersize=7, color="#1f77b4", label="MinorCPU (mem random, 86.07M insts)")
    for x, y in zip(sizes, ipcs):
        ax.annotate(f"{y:.4f}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)

    ax.set_xscale("log", base=2)
    ax.set_xticks(sizes)
    ax.set_xticklabels([f"{s} KB\n(L2: {s*8} KB)" for s in sizes])
    ax.set_ylim(0.150, 0.176)
    ax.set_title("IPC vs. L1 Cache Size (MinorCPU, Random-Access Memory Workload)", fontsize=12, fontweight="bold")
    ax.set_xlabel("L1I / L1D Cache Size (2-way) & Paired L2 Size (8-way)", fontsize=10)
    ax.set_ylabel("Instructions Per Cycle (IPC)", fontsize=10)
    ax.legend(loc="upper left", frameon=True)
    style_axes(ax)
    fig.text(0.5, 0.01, "Note: m5out_256KB excluded (truncated at 4.15M instructions vs. 86.07M full run).", ha="center", fontsize=8, color="#555555")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(GRAPHS_DIR / "ipc_vs_cache_size.png")
    plt.close(fig)


def plot_miss_rate_vs_cache_size(data: dict[str, dict]) -> None:
    keys = ["m5out_8KB", "m5out_16KB", "m5out_32KB", "m5out_64KB", "m5out_128KB"]
    sizes = [data[k]["l1d_size_kb"] for k in keys]
    l1d_pct = [data[k]["l1d_miss_rate"] * 100.0 for k in keys]
    l2_pct = [data[k]["l2_miss_rate"] * 100.0 for k in keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=150)

    ax1.plot(sizes, l1d_pct, marker="s", linewidth=2.2, color="#d62728")
    for x, y in zip(sizes, l1d_pct):
        ax1.annotate(f"{y:.3f}%", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5)
    ax1.set_xscale("log", base=2)
    ax1.set_xticks(sizes)
    ax1.set_xticklabels([f"{s}KB" for s in sizes])
    ax1.set_ylim(2.24, 2.38)
    ax1.set_title("L1D Cache Miss Rate vs. L1 Size", fontsize=11, fontweight="bold")
    ax1.set_xlabel("L1D Cache Size (2-way)", fontsize=10)
    ax1.set_ylabel("L1D Overall Miss Rate (%)", fontsize=10)
    style_axes(ax1)

    ax2.plot(sizes, l2_pct, marker="^", linewidth=2.2, color="#2ca02c")
    for x, y in zip(sizes, l2_pct):
        ax2.annotate(f"{y:.2f}%", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5)
    ax2.set_xscale("log", base=2)
    ax2.set_xticks(sizes)
    ax2.set_xticklabels([f"{s*8}KB" for s in sizes])
    ax2.set_ylim(72, 103)
    ax2.set_title("L2 Cache Miss Rate vs. L2 Size", fontsize=11, fontweight="bold")
    ax2.set_xlabel("L2 Cache Size (8-way)", fontsize=10)
    ax2.set_ylabel("L2 Overall Miss Rate (%)", fontsize=10)
    style_axes(ax2)

    fig.suptitle("Cache Miss Rates Across Cache Hierarchy Sizes (MinorCPU, mem random)", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0.02, 1, 0.95])
    fig.savefig(GRAPHS_DIR / "cache_miss_rate_vs_size.png")
    plt.close(fig)


def plot_associativity_sweep(data: dict[str, dict]) -> None:
    keys = ["m5out_assoc1", "m5out_assoc2", "m5out_assoc4", "m5out_assoc8"]
    assocs = [data[k]["l1_assoc"] for k in keys]
    ipcs = [data[k]["ipc"] for k in keys]
    l1d_pct = [data[k]["l1d_miss_rate"] * 100.0 for k in keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.5), dpi=150)

    ax1.plot(assocs, ipcs, marker="o", linewidth=2.2, color="#1f77b4")
    for x, y in zip(assocs, ipcs):
        ax1.annotate(f"{y:.5f}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5)
    ax1.set_xscale("log", base=2)
    ax1.set_xticks(assocs)
    ax1.set_xticklabels([f"{a}-way" for a in assocs])
    ax1.set_ylim(0.2210, 0.2226)
    ax1.set_title("IPC vs. L1 Associativity (32 KB L1)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("L1 Associativity", fontsize=10)
    ax1.set_ylabel("IPC", fontsize=10)
    style_axes(ax1)

    ax2.plot(assocs, l1d_pct, marker="s", linewidth=2.2, color="#ff7f0e")
    for x, y in zip(assocs, l1d_pct):
        ax2.annotate(f"{y:.4f}%", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5)
    ax2.set_xscale("log", base=2)
    ax2.set_xticks(assocs)
    ax2.set_xticklabels([f"{a}-way" for a in assocs])
    ax2.set_ylim(1.61, 1.71)
    ax2.set_title("L1D Miss Rate vs. L1 Associativity", fontsize=11, fontweight="bold")
    ax2.set_xlabel("L1 Associativity", fontsize=10)
    ax2.set_ylabel("L1D Overall Miss Rate (%)", fontsize=10)
    style_axes(ax2)

    fig.suptitle("L1 Associativity Sweep (MinorCPU, Sequential mem, 15.10M insts)", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(GRAPHS_DIR / "associativity_sweep.png")
    plt.close(fig)


def plot_ipc_across_workloads(data: dict[str, dict]) -> None:
    workloads = ["compute", "branch", "mem"]
    minor_keys = ["m5out_compute_minor", "m5out_branch_minor", "m5out_mem_minor"]
    o3_keys = ["m5out_compute_o3", "m5out_branch_o3", "m5out_mem_o3"]

    minor_ipcs = [data[k]["ipc"] for k in minor_keys]
    o3_ipcs = [data[k]["ipc"] for k in o3_keys]

    x = list(range(len(workloads)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    b1 = ax.bar([i - width / 2 for i in x], minor_ipcs, width, label="MinorCPU (In-Order)", color="#4c72b0")
    b2 = ax.bar([i + width / 2 for i in x], o3_ipcs, width, label="O3CPU (Out-of-Order)", color="#dd8452")

    for bar in b1 + b2:
        h = bar.get_height()
        ax.annotate(f"{h:.3f}", (bar.get_x() + bar.get_width() / 2, h),
                    textcoords="offset points", xytext=(0, 4), ha="center", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(["Compute-Heavy\n(compute)", "Branch-Heavy\n(branch)", "Memory-Heavy\n(mem seq)"])
    ax.set_ylim(0, 0.80)
    ax.set_title("IPC Comparison Across Workloads: MinorCPU vs. O3CPU (32 KB L1 / 256 KB L2)", fontsize=11.5, fontweight="bold")
    ax.set_ylabel("Instructions Per Cycle (IPC)", fontsize=10)
    ax.legend(frameon=True)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(GRAPHS_DIR / "ipc_across_workloads.png")
    plt.close(fig)


def plot_case4_matrix(data: dict[str, dict]) -> None:
    labels = ["Small + MinorCPU\n(16KB/128KB)", "Small + O3CPU\n(16KB/128KB)",
              "Large + MinorCPU\n(64KB/512KB)", "Large + O3CPU\n(64KB/512KB)"]
    branch_keys = ["m5out_case_4_A_branch", "m5out_case_4_B_branch", "m5out_case_4_C_branch", "m5out_case_4_D_branch"]
    mem_keys = ["m5out_case_4_A_mem", "m5out_case_4_B_mem", "m5out_case_4_C_mem", "m5out_case_4_D_mem"]

    b_ipcs = [data[k]["ipc"] for k in branch_keys]
    m_ipcs = [data[k]["ipc"] for k in mem_keys]

    x = list(range(len(labels)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
    bars1 = ax.bar([i - width / 2 for i in x], b_ipcs, width, label="branch workload", color="#55a868")
    bars2 = ax.bar([i + width / 2 for i in x], m_ipcs, width, label="mem (seq) workload", color="#8172b3")

    for bar in bars1 + bars2:
        h = bar.get_height()
        ax.annotate(f"{h:.3f}", (bar.get_x() + bar.get_width() / 2, h),
                    textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8.5)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 0.72)
    ax.set_title("Combined Cache Size × CPU Model Matrix (Case 4)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Instructions Per Cycle (IPC)", fontsize=10)
    ax.legend(frameon=True)
    style_axes(ax)
    fig.tight_layout()
    fig.savefig(GRAPHS_DIR / "case4_cache_cpu_matrix.png")
    plt.close(fig)


def plot_branch_misprediction_o3(data: dict[str, dict]) -> None:
    keys = ["m5out_branch_o3", "m5out_compute_o3", "m5out_mem_o3"]
    names = ["branch\n(rand()%2)", "compute\n(FP loop)", "mem (seq)\n(array sum)"]
    total_rates = [data[k]["bp_mispred_rate_total"] * 100.0 for k in keys]
    cond_rates = [data[k]["bp_mispred_rate_cond"] * 100.0 for k in keys]

    x = list(range(len(names)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    b1 = ax.bar([i - width / 2 for i in x], total_rates, width, label="Mispredicts / Total BP Lookups (%)", color="#c44e52")
    b2 = ax.bar([i + width / 2 for i in x], cond_rates, width, label="Mispredicts / Cond. Predictions (%)", color="#dd8452")

    for bar in b1 + b2:
        h = bar.get_height()
        ax.annotate(f"{h:.2f}%", (bar.get_x() + bar.get_width() / 2, h),
                    textcoords="offset points", xytext=(0, 4), ha="center", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylim(0, 3.2)
    ax.set_title("O3CPU TournamentBP Misprediction Rates Across Workloads", fontsize=12, fontweight="bold")
    ax.set_ylabel("Branch Misprediction Rate (%)", fontsize=10)
    ax.legend(frameon=True)
    style_axes(ax)
    fig.text(0.5, 0.01, "Note: All existing runs use TournamentBP; LocalBP / BiModeBP / LTAGE sweeps are pending.", ha="center", fontsize=8, color="#555555")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(GRAPHS_DIR / "branch_misprediction_o3.png")
    plt.close(fig)


def main() -> None:
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_metrics()
    plot_ipc_vs_cache_size(data)
    plot_miss_rate_vs_cache_size(data)
    plot_associativity_sweep(data)
    plot_ipc_across_workloads(data)
    plot_case4_matrix(data)
    plot_branch_misprediction_o3(data)
    print(f"Generated 6 graphs in {GRAPHS_DIR}")


if __name__ == "__main__":
    main()
