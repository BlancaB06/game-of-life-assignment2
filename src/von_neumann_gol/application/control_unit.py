from __future__ import annotations

from dataclasses import dataclass

from von_neumann_gol.application.assembler import OPCODES
from von_neumann_gol.application.eu import ExecutionUnit
from von_neumann_gol.domain.alu import AluOp
from von_neumann_gol.domain.memory import Ram8Bit
from von_neumann_gol.domain.registers import RegisterBank
from von_neumann_gol.domain.validators import ValidationError

_OPCODE_TO_NAME = {v: k for k, v in OPCODES.items()}


@dataclass(frozen=True)
class StepReport:
    instruction: str
    pc_before: int
    pc_after: int
    halted: bool
    div_by_zero: bool = False


class ControlUnit:
    """Fetch-Decode-Execute controller over RAM, Registers, and ExecutionUnit."""

    def __init__(self, memory: Ram8Bit, registers: RegisterBank, eu: ExecutionUnit) -> None:
        self._memory = memory
        self._registers = registers
        self._eu = eu
        self.halted = False

    def _fetch_byte(self) -> int:
        pc = self._registers.pc.value
        byte = self._memory.read(pc)
        self._registers.pc.write((pc + 1) & 0xFF)
        return byte

    def step(self) -> StepReport:
        pc_before = self._registers.pc.value
        if self.halted:
            return StepReport("HLT", pc_before, pc_before, halted=True)

        opcode = self._fetch_byte()
        mnemonic = _OPCODE_TO_NAME.get(opcode)
        if mnemonic is None:
            raise ValidationError(f"Invalid opcode 0x{opcode:02X} at PC={pc_before}.")
        if mnemonic == "NOP":
            return StepReport("NOP", pc_before, self._registers.pc.value, halted=False)

        if mnemonic == "HLT":
            self.halted = True
            return StepReport("HLT", pc_before, self._registers.pc.value, halted=True)

        if mnemonic == "LOAD_IMM":
            reg_idx = self._fetch_byte()
            imm = self._fetch_byte()
            self._registers.get_gp(reg_idx).write(imm)
            return StepReport("LOAD_IMM", pc_before, self._registers.pc.value, halted=False)

        if mnemonic == "MOV_RM":
            reg_idx = self._fetch_byte()
            addr = self._fetch_byte()
            self._eu.mov_ram_to_reg(addr, reg_idx)
            return StepReport("MOV_RM", pc_before, self._registers.pc.value, halted=False)

        if mnemonic == "MOV_MR":
            addr = self._fetch_byte()
            reg_idx = self._fetch_byte()
            self._eu.mov_reg_to_ram(reg_idx, addr)
            return StepReport("MOV_MR", pc_before, self._registers.pc.value, halted=False)

        if mnemonic == "MOV_RR":
            dst = self._fetch_byte()
            src = self._fetch_byte()
            self._eu.mov_reg_to_reg(src, dst)
            return StepReport("MOV_RR", pc_before, self._registers.pc.value, halted=False)

        dst = self._fetch_byte()
        reg_a = self._fetch_byte()
        reg_b = self._fetch_byte()
        op_map = {
            "ADD": AluOp.ADD,
            "SUB": AluOp.SUB,
            "MUL": AluOp.MUL,
            "DIV": AluOp.DIV,
        }
        res = self._eu.execute_alu_into_reg(op_map[mnemonic], reg_a, reg_b, dst)
        return StepReport(
            mnemonic,
            pc_before,
            self._registers.pc.value,
            halted=False,
            div_by_zero=res.div_by_zero,
        )