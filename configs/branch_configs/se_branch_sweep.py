"""
gem5 v25.1.0.0 SE-mode configuration script for branch predictor exploration
across MinorCPU and O3CPU (TournamentBP, LocalBP, BiModeBP, LTAGE).
"""

import argparse
import m5
from m5.objects import (
    BiModeBP,
    BranchPredictor,
    LTAGE,
    LocalBP,
    Root,
    TournamentBP,
)

from cache_configs.se_cache_sweep import build_system  # type: ignore


PREDICTORS = {
    "TournamentBP": TournamentBP,
    "LocalBP": LocalBP,
    "BiModeBP": BiModeBP,
    "LTAGE": LTAGE,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="gem5 SE branch predictor sweep")
    parser.add_argument("--cmd", required=True, help="Path to compiled x86_64 binary")
    parser.add_argument("--cpu-type", choices=["minor", "o3"], default="o3")
    parser.add_argument("--bp-type", choices=list(PREDICTORS.keys()), default="TournamentBP")
    parser.add_argument("--l1-size", default="32kB")
    parser.add_argument("--l1-assoc", type=int, default=2)
    parser.add_argument("--l2-size", default="256kB")
    parser.add_argument("--l2-assoc", type=int, default=8)
    args = parser.parse_args()

    system = build_system(args)
    system.cpu.branchPred = BranchPredictor(conditionalBranchPred=PREDICTORS[args.bp_type]())

    root = Root(full_system=False, system=system)
    m5.instantiate()
    exit_event = m5.simulate()
    print(f"Exited @ tick {m5.curTick()} because {exit_event.getCause()}")


if __name__ == "__main__":
    main()
