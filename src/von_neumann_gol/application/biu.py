from __future__ import annotations

from von_neumann_gol.domain.memory import Ram8Bit
from von_neumann_gol.domain.registers import RegisterBank
from von_neumann_gol.domain.validators import validate_byte


class BusInterfaceUnit:
    """Manages RAM <-> Register transfers via MAR and MDR."""

    def __init__(self, memory: Ram8Bit, registers: RegisterBank) -> None:
        self._memory = memory
        self._registers = registers

    def read_from_ram(self, address: int) -> int:
        addr = validate_byte(address, "address")
        self._registers.mar.write(addr)
        value = self._memory.read(addr)
        self._registers.mdr.write(value)
        return value

    def write_to_ram(self, address: int, value: int) -> None:
        addr = validate_byte(address, "address")
        val = validate_byte(value, "value")
        self._registers.mar.write(addr)
        self._registers.mdr.write(val)
        self._memory.write(addr, val)

    def mov_ram_to_reg(self, address: int, reg_index: int) -> None:
        val = self.read_from_ram(address)
        self._registers.get_gp(reg_index).write(val)

    def mov_reg_to_ram(self, reg_index: int, address: int) -> None:
        val = self._registers.get_gp(reg_index).value
        self.write_to_ram(address, val)