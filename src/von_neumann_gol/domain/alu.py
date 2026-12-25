from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from von_neumann_gol.domain.adders import ripple_adder_8bit
from von_neumann_gol.domain.gates import bit_not
from von_neumann_gol.domain.registers import bits_lsb_to_byte, byte_to_bits_lsb
from von_neumann_gol.domain.validators import ValidationError, validate_byte


class AluOp(str, Enum):
    ADD = "ADD"
    SUB = "SUB"
    MUL = "MUL"
    DIV = "DIV"


@dataclass(frozen=True)
class AluResult:
    result: int
    remainder: int = 0
    carry: int = 0
    overflow: int = 0
    zero: int = 0
    div_by_zero: bool = False


def _twos_complement_8bit(value: int) -> list[int]:
    bits = byte_to_bits_lsb(value)
    inverted = [bit_not(b) for b in bits]
    one = [1, 0, 0, 0, 0, 0, 0, 0]
    return ripple_adder_8bit(inverted, one).bits_lsb_first


class ALU:
    def execute(self, op: AluOp, a: int, b: int) -> AluResult:
        a_val = validate_byte(a, "a")
        b_val = validate_byte(b, "b")

        if op == AluOp.ADD:
            res = ripple_adder_8bit(byte_to_bits_lsb(a_val), byte_to_bits_lsb(b_val))
            out = bits_lsb_to_byte(res.bits_lsb_first)
            return AluResult(
                result=out,
                carry=res.carry_out,
                overflow=res.overflow,
                zero=1 if out == 0 else 0,
            )

        if op == AluOp.SUB:
            b_neg_bits = _twos_complement_8bit(b_val)
            res = ripple_adder_8bit(byte_to_bits_lsb(a_val), b_neg_bits)
            out = bits_lsb_to_byte(res.bits_lsb_first)
            # In subtraction via two's complement, borrow occurs when carry_out == 0.
            borrow = bit_not(res.carry_out)
            return AluResult(
                result=out,
                carry=borrow,
                overflow=res.overflow,
                zero=1 if out == 0 else 0,
            )

        if op == AluOp.MUL:
            acc_bits = [0] * 8
            multiplicand = a_val
            multiplier_bits = byte_to_bits_lsb(b_val)
            overflow = 0

            for bit in multiplier_bits:
                if bit == 1:
                    add_res = ripple_adder_8bit(acc_bits, byte_to_bits_lsb(multiplicand))
                    acc_bits = add_res.bits_lsb_first
                    if add_res.carry_out == 1 or add_res.overflow == 1:
                        overflow = 1
                # Shift multiplicand left by 1 via addition with itself.
                shift_res = ripple_adder_8bit(byte_to_bits_lsb(multiplicand), byte_to_bits_lsb(multiplicand))
                if shift_res.carry_out == 1:
                    overflow = 1
                multiplicand = bits_lsb_to_byte(shift_res.bits_lsb_first)

            out = bits_lsb_to_byte(acc_bits)
            return AluResult(
                result=out,
                overflow=overflow,
                zero=1 if out == 0 else 0,
            )

        if op == AluOp.DIV:
            if b_val == 0:
                return AluResult(result=0, remainder=0, div_by_zero=True, zero=1)

            quotient = 0
            remainder = 0
            for bit_pos in range(7, -1, -1):
                remainder = ((remainder << 1) | ((a_val >> bit_pos) & 1)) & 0xFF
                if remainder >= b_val:
                    sub_res = self.execute(AluOp.SUB, remainder, b_val)
                    remainder = sub_res.result
                    quotient |= 1 << bit_pos

            quotient &= 0xFF
            return AluResult(
                result=quotient,
                remainder=remainder,
                zero=1 if quotient == 0 else 0,
            )

        raise ValidationError(f"Unsupported ALU operation: {op!r}.")