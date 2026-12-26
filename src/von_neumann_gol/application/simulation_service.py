from __future__ import annotations

from von_neumann_gol.application.assembler import assemble_program
from von_neumann_gol.application.biu import BusInterfaceUnit
from von_neumann_gol.application.control_unit import ControlUnit, StepReport
from von_neumann_gol.application.eu import ExecutionUnit
from von_neumann_gol.domain.alu import ALU
from von_neumann_gol.domain.game_of_life import GameOfLifeGrid
from von_neumann_gol.domain.memory import Ram8Bit
from von_neumann_gol.domain.registers import RegisterBank


class SimulationService:
    """High-level coordinator connecting the von Neumann CPU and Game of Life grid."""

    def __init__(self, ram_size: int = 256, grid_width: int = 32, grid_height: int = 16) -> None:
        self.memory = Ram8Bit(size=ram_size)
        self.registers = RegisterBank(general_purpose_count=4)
        self.alu = ALU()
        self.biu = BusInterfaceUnit(self.memory, self.registers)
        self.eu = ExecutionUnit(self.alu, self.registers, self.biu)
        self.control_unit = ControlUnit(self.memory, self.registers, self.eu)
        self.grid = GameOfLifeGrid(width=grid_width, height=grid_height)
        self.cycles = 0

    def load_assembly(self, lines: list[str], start_address: int = 0) -> None:
        bytecode = assemble_program(lines)
        self.memory.load_program(bytecode, start_address=start_address)
        self.registers.pc.write(start_address)
        self.control_unit.halted = False
        self.cycles = 0
        self.sync_grid()

    def step(self) -> StepReport:
        report = self.control_unit.step()
        self.cycles += 1
        self.grid.step()
        self.sync_grid()
        return report

    def run_until_halt(self, max_steps: int = 100) -> list[StepReport]:
        reports: list[StepReport] = []
        for _ in range(max_steps):
            report = self.step()
            reports.append(report)
            if report.halted:
                break
        return reports

    def sync_grid(self) -> None:
        reg_bytes = [
            self.registers.pc.value,
            self.registers.ac.value,
            self.registers.mar.value,
            self.registers.mdr.value,
            *(r.value for r in self.registers.gp),
        ]
        self.grid.project_bytes(reg_bytes, row_start=0)
        self.grid.project_bytes(self.memory.snapshot()[:4], row_start=1)