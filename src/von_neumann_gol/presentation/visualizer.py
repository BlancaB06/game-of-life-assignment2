from __future__ import annotations

from von_neumann_gol.application.simulation_service import SimulationService


def render_grid_ascii(grid: list[list[int]], alive_char: str = "#", dead_char: str = ".") -> str:
    return "\n".join("".join(alive_char if cell else dead_char for cell in row) for row in grid)


def render_cpu_summary(sim: SimulationService) -> str:
    regs = sim.registers
    gp_str = ", ".join(f"{r.name}={r.value}" for r in regs.gp)
    flags = sim.eu.last_flags
    flags_str = (
        f"C={flags.carry} V={flags.overflow} Z={flags.zero} DBZ={int(flags.div_by_zero)}"
        if flags is not None
        else "C=0 V=0 Z=0 DBZ=0"
    )
    return (
        f"Cycle={sim.cycles} | PC={regs.pc.value} AC={regs.ac.value} "
        f"MAR={regs.mar.value} MDR={regs.mdr.value} | {gp_str} | {flags_str} | "
        f"Halted={sim.control_unit.halted}"
    )


def render_frame(sim: SimulationService) -> str:
    header = render_cpu_summary(sim)
    board = render_grid_ascii(sim.grid.snapshot())
    return f"{header}\n{board}"