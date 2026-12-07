"""
gem5 v25.1.0.0 SE-mode configuration script for cache hierarchy exploration
(L1I/L1D size, associativity, and paired L2 size sweeps).

Matches the system parameters observed in results/raw_stats/*/config.json:
- ISA: X86
- Clock: 2 GHz (500 ticks)
- Memory: DDR3_1600_8x8 / MemCtrl
- CPU: BaseMinorCPU or BaseO3CPU
"""

import argparse
import m5
from m5.objects import (
    AddrRange,
    Cache,
    DDR3_1600_8x8,
    L2XBar,
    MemCtrl,
    Process,
    Root,
    SrcClockDomain,
    System,
    SystemXBar,
    VoltageDomain,
    X86MinorCPU,
    X86O3CPU,
)


class L1Cache(Cache):
    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 20

    def __init__(self, size: str, assoc: int):
        super().__init__()
        self.size = size
        self.assoc = assoc


class L2Cache(Cache):
    assoc = 8
    tag_latency = 20
    data_latency = 20
    response_latency = 20
    mshrs = 20
    tgts_per_mshr = 12

    def __init__(self, size: str, assoc: int):
        super().__init__()
        self.size = size
        self.assoc = assoc


def build_system(args: argparse.Namespace) -> System:
    system = System()
    system.clk_domain = SrcClockDomain(clock="1GHz", voltage_domain=VoltageDomain())
    system.cpu_clk_domain = SrcClockDomain(clock="2GHz", voltage_domain=VoltageDomain())
    system.mem_mode = "timing"
    system.mem_ranges = [AddrRange("512MB")]
    system.cache_line_size = 64

    system.cpu = X86O3CPU(clk_domain=system.cpu_clk_domain) if args.cpu_type == "o3" else X86MinorCPU(clk_domain=system.cpu_clk_domain)
    system.cpu.icache = L1Cache(args.l1_size, args.l1_assoc)
    system.cpu.dcache = L1Cache(args.l1_size, args.l1_assoc)

    system.cpu.icache.cpu_side = system.cpu.icache_port
    system.cpu.dcache.cpu_side = system.cpu.dcache_port

    system.l2bus = L2XBar()
    system.cpu.icache.mem_side = system.l2bus.cpu_side_ports
    system.cpu.dcache.mem_side = system.l2bus.cpu_side_ports

    system.l2 = L2Cache(args.l2_size, args.l2_assoc)
    system.l2.cpu_side = system.l2bus.mem_side_ports

    system.membus = SystemXBar()
    system.l2.mem_side = system.membus.cpu_side_ports

    system.cpu.createInterruptController()
    system.cpu.interrupts[0].pio = system.membus.mem_side_ports
    system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
    system.cpu.interrupts[0].int_responder = system.membus.mem_side_ports

    system.mem_ctrl = MemCtrl(dram=DDR3_1600_8x8(range=system.mem_ranges[0]))
    system.mem_ctrl.port = system.membus.mem_side_ports
    system.system_port = system.membus.cpu_side_ports

    system.workload = m5.objects.SEWorkload.init_compatible(args.cmd)
    process = Process(cmd=[args.cmd])
    system.cpu.workload = process
    system.cpu.createThreads()
    return system


def main() -> None:
    parser = argparse.ArgumentParser(description="gem5 SE cache hierarchy sweep")
    parser.add_argument("--cmd", required=True, help="Path to compiled x86_64 binary")
    parser.add_argument("--cpu-type", choices=["minor", "o3"], default="minor")
    parser.add_argument("--l1-size", default="32kB")
    parser.add_argument("--l1-assoc", type=int, default=2)
    parser.add_argument("--l2-size", default="256kB")
    parser.add_argument("--l2-assoc", type=int, default=8)
    args = parser.parse_args()

    root = Root(full_system=False, system=build_system(args))
    m5.instantiate()
    exit_event = m5.simulate()
    print(f"Exited @ tick {m5.curTick()} because {exit_event.getCause()}")


if __name__ == "__main__":
    main()
