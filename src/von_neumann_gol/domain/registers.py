from __future__ import annotations

from dataclasses import dataclass

from von_neumann_gol.domain.validators import ValidationError, validate_bit_width, validate_byte


def byte_to_bits_lsb(value: int) -> list[int]:
    value = validate_byte(value, "value")
    return [(value >> i) & 1 for i in range(8)]


def bits_lsb_to_byte(bits_lsb_first: list[int] | tuple[int, ...]) -> int:
    bits = validate_bit_width(bits_lsb_first, width=8, name="bits_lsb_first")
    total = 0
    for idx, bit in enumerate(bits):
        total |= bit << idx
    return total


@dataclass
class Register8:
    name: str
    _value: int = 0

    def __post_init__(self) -> None:
        self._value = validate_byte(self._value, self.name)

    @property
    def value(self) -> int:
        return self._value

    def write(self, value: int) -> None:
        self._value = validate_byte(value, self.name)

    def write_bits_lsb(self, bits_lsb_first: list[int] | tuple[int, ...]) -> None:
        self._value = bits_lsb_to_byte(bits_lsb_first)

    def read_bits_lsb(self) -> list[int]:
        return byte_to_bits_lsb(self._value)

    def clear(self) -> None:
        self._value = 0


class RegisterBank:
    def __init__(self, general_purpose_count: int = 4) -> None:
        if isinstance(general_purpose_count, bool) or not isinstance(general_purpose_count, int) or general_purpose_count <= 0:
            raise ValidationError("general_purpose_count must be a positive integer.")

        self.ac = Register8("AC")
        self.pc = Register8("PC")
        self.mar = Register8("MAR")
        self.mdr = Register8("MDR")
        self.gp = [Register8(f"R{i}") for i in range(general_purpose_count)]

    def get_gp(self, index: int) -> Register8:
        if isinstance(index, bool) or not isinstance(index, int) or not (0 <= index < len(self.gp)):
            raise ValidationError(f"General-purpose register index out of range: {index!r}.")
        return self.gp[index]

    def reset_all(self) -> None:
        for reg in (self.ac, self.pc, self.mar, self.mdr, *self.gp):
            reg.clear()