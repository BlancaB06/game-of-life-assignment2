from __future__ import annotations

from von_neumann_gol.domain.validators import validate_bit


def bit_not(a: int) -> int:
    a = validate_bit(a, "a")
    return 1 if a == 0 else 0


def bit_and(a: int, b: int) -> int:
    a = validate_bit(a, "a")
    b = validate_bit(b, "b")
    return 1 if (a == 1 and b == 1) else 0


def bit_or(a: int, b: int) -> int:
    a = validate_bit(a, "a")
    b = validate_bit(b, "b")
    return 1 if (a == 1 or b == 1) else 0


def bit_nand(a: int, b: int) -> int:
    return bit_not(bit_and(a, b))


def bit_xor(a: int, b: int) -> int:
    return bit_and(bit_or(a, b), bit_nand(a, b))