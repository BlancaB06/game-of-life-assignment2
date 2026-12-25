from __future__ import annotations


class ValidationError(ValueError):
    """Raised when hardware or simulation inputs violate domain invariants."""


def validate_bit(value: int, name: str = "bit") -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f"{name} must be an integer 0 or 1, got {value!r}.")
    if value not in (0, 1):
        raise ValidationError(f"{name} must be 0 or 1, got {value}.")
    return value


def validate_byte(value: int, name: str = "byte") -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f"{name} must be an integer in [0, 255], got {value!r}.")
    if not (0 <= value <= 255):
        raise ValidationError(f"{name} must be in [0, 255], got {value}.")
    return value


def validate_bit_width(
    bits: list[int] | tuple[int, ...],
    width: int = 8,
    name: str = "bits",
) -> list[int]:
    if not isinstance(bits, (list, tuple)):
        raise ValidationError(f"{name} must be a list or tuple of bits.")
    if len(bits) != width:
        raise ValidationError(f"{name} must have length {width}, got {len(bits)}.")
    return [validate_bit(bit, f"{name}[{idx}]") for idx, bit in enumerate(bits)]