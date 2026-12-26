from __future__ import annotations

from von_neumann_gol.application.biu import BusInterfaceUnit
from von_neumann_gol.domain.alu import ALU, AluOp, AluResult
from von_neumann_gol.domain.registers import RegisterBank


class ExecutionUnit:
    """Coordinates arithmetic/logic execution and delegates memory transfers to BIU."""

    def __init__(self, alu: ALU, registers: RegisterBank, biu: BusInterfaceUnit) -> None:
        self._alu = alu
        self._registers = registers
        self._biu = biu
        self.last_flags: AluResult | None = None

    def mov_reg_to_reg(self, src_index: int, dst_index: int) -> None:
        val = self._registers.get_gp(src_index).value
        self._registers.get_gp(dst_index).write(val)

    def mov_ram_to_reg(self, address: int, dst_index: int) -> None:
        self._biu.mov_ram_to_reg(address, dst_index)

    def mov_reg_to_ram(self, src_index: int, address: int) -> None:
        self._biu.mov_reg_to_ram(src_index, address)

    def execute_alu_into_reg(self, op: AluOp, reg_a: int, reg_b: int, dst_reg: int) -> AluResult:
        a_val = self._registers.get_gp(reg_a).value
        b_val = self._registers.get_gp(reg_b).value
        result = self._alu.execute(op, a_val, b_val)
        self._registers.get_gp(dst_reg).write(result.result)
        self._registers.ac.write(result.result)
        self.last_flags = result
        return result