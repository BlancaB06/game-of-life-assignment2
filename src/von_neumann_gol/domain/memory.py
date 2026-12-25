from __future__ import annotations

from von_neumann_gol.domain.validators import ValidationError, validate_byte


class Ram8Bit:
    def __init__(self, size: int = 256) -> None:
        if isinstance(size, bool) or not isinstance(size, int) or not (1 <= size <= 256):
            raise ValidationError("RAM size must be an integer in [1, 256].")
        self._cells: list[int] = [0] * size

    @property
    def size(self) -> int:
        return len(self._cells)

    def _validate_address(self, address: int) -> int:
        addr = validate_byte(address, "address")
        if addr >= len(self._cells):
            raise ValidationError(f"Address {addr} out of bounds for RAM size {len(self._cells)}.")
        return addr

    def read(self, address: int) -> int:
        addr = self._validate_address(address)
        return self._cells[addr]

    def write(self, address: int, value: int) -> None:
        addr = self._validate_address(address)
        self._cells[addr] = validate_byte(value, "value")

    def load_program(self, program: list[int] | tuple[int, ...], start_address: int = 0) -> None:
        if not isinstance(program, (list, tuple)):
            raise ValidationError("program must be a list or tuple of bytes.")
        start = self._validate_address(start_address)
        if start + len(program) > len(self._cells):
            raise ValidationError("Program does not fit in RAM from the specified start address.")
        for offset, byte in enumerate(program):
            self._cells[start + offset] = validate_byte(byte, f"program[{offset}]")

    def clear(self) -> None:
        self._cells = [0] * len(self._cells)

    def snapshot(self) -> list[int]:
        return list(self._cells)