from __future__ import annotations

from von_neumann_gol.domain.validators import ValidationError, validate_byte

OPCODES: dict[str, int] = {
    "NOP": 0x00,
    "HLT": 0x01,
    "LOAD_IMM": 0x02,  # reg, imm
    "MOV_RM": 0x03,    # reg, addr
    "MOV_MR": 0x04,    # addr, reg
    "MOV_RR": 0x05,    # dst_reg, src_reg
    "ADD": 0x10,       # dst_reg, reg_a, reg_b
    "SUB": 0x11,       # dst_reg, reg_a, reg_b
    "MUL": 0x12,       # dst_reg, reg_a, reg_b
    "DIV": 0x13,       # dst_reg, reg_a, reg_b
}


def assemble_program(lines: list[str]) -> list[int]:
    """Assembles simple textual instructions into a flat byte list for RAM."""
    if not isinstance(lines, list):
        raise ValidationError("lines must be a list of instruction strings.")

    bytecode: list[int] = []
    for line_no, raw_line in enumerate(lines, start=1):
        cleaned = raw_line.split("#", 1)[0].strip()
        if not cleaned:
            continue

        parts = [p.strip() for p in cleaned.replace(",", " ").split() if p.strip()]
        mnemonic = parts[0].upper()
        if mnemonic not in OPCODES:
            raise ValidationError(f"Unknown instruction {mnemonic!r} at line {line_no}.")

        opcode = OPCODES[mnemonic]
        args = [_parse_operand(tok, line_no) for tok in parts[1:]]

        expected_args = {
            "NOP": 0,
            "HLT": 0,
            "LOAD_IMM": 2,
            "MOV_RM": 2,
            "MOV_MR": 2,
            "MOV_RR": 2,
            "ADD": 3,
            "SUB": 3,
            "MUL": 3,
            "DIV": 3,
        }[mnemonic]

        if len(args) != expected_args:
            raise ValidationError(
                f"{mnemonic} at line {line_no} expects {expected_args} operands, got {len(args)}."
            )

        bytecode.append(opcode)
        bytecode.extend(args)

    return bytecode


def _parse_operand(token: str, line_no: int) -> int:
    upper = token.upper()
    if upper.startswith("R") and upper[1:].isdigit():
        return validate_byte(int(upper[1:]), f"register at line {line_no}")
    try:
        val = int(token, 0)
    except ValueError as exc:
        raise ValidationError(f"Invalid operand {token!r} at line {line_no}.") from exc
    return validate_byte(val, f"operand at line {line_no}")