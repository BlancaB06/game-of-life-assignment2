from __future__ import annotations

from dataclasses import dataclass

from von_neumann_gol.domain.gates import bit_and, bit_or, bit_xor
from von_neumann_gol.domain.validators import validate_bit, validate_bit_width


@dataclass(frozen=True)
class AdderResult:
    sum_bit: int
    carry_out: int


@dataclass(frozen=True)
class RippleAdder8Result:
    bits_lsb_first: list[int]
    carry_out: int
    overflow: int


def half_adder(a: int, b: int) -> AdderResult:
    a = validate_bit(a, "a")
    b = validate_bit(b, "b")
    return AdderResult(
        sum_bit=bit_xor(a, b),
        carry_out=bit_and(a, b),
    )


def full_adder(a: int, b: int, carry_in: int = 0) -> AdderResult:
    carry_in = validate_bit(carry_in, "carry_in")
    first = half_adder(a, b)
    second = half_adder(first.sum_bit, carry_in)
    carry_out = bit_or(first.carry_out, second.carry_out)
    return AdderResult(sum_bit=second.sum_bit, carry_out=carry_out)


def ripple_adder_8bit(
    a_lsb_first: list[int],
    b_lsb_first: list[int],
    carry_in: int = 0,
) -> RippleAdder8Result:
    a_bits = validate_bit_width(a_lsb_first, width=8, name="a_lsb_first")
    b_bits = validate_bit_width(b_lsb_first, width=8, name="b_lsb_first")
    carry = validate_bit(carry_in, "carry_in")

    result_bits: list[int] = []
    carry_into_msb = 0
    for idx in range(8):
        if idx == 7:
            carry_into_msb = carry
        stage = full_adder(a_bits[idx], b_bits[idx], carry)
        result_bits.append(stage.sum_bit)
        carry = stage.carry_out

    overflow = bit_xor(carry_into_msb, carry)
    return RippleAdder8Result(
        bits_lsb_first=result_bits,
        carry_out=carry,
        overflow=overflow,
    )