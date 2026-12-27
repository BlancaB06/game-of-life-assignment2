import pytest

from von_neumann_gol.application.assembler import assemble_program
from von_neumann_gol.application.simulation_service import SimulationService
from von_neumann_gol.domain.validators import ValidationError


def test_end_to_end_arithmetic_and_mov_with_gol_sync():
    sim = SimulationService(ram_size=128, grid_width=64, grid_height=8)
    invalid_program = [
        "LOAD_IMM R0, 12",
        "MUL R1, R0, 999",  # out of 8-bit byte range [0, 255]
    ]
    with pytest.raises(ValidationError):
        assemble_program(invalid_program)

    valid_program = [
        "LOAD_IMM R0, 12",
        "LOAD_IMM R1, 8",
        "ADD R2, R0, R1",       # R2 = 20
        "MOV_MR 60, R2",       # RAM[60] = 20
        "MOV_RM R3, 60",       # R3 = 20
        "SUB R0, R3, R1",       # R0 = 12
        "MUL R0, R3, R1",       # R0 = 20 * 8 = 160 (overflow=1)
        "DIV R1, R0, R3",       # R1 = 160 / 20 = 8
        "MOV_RR R2, R1",       # R2 = 8
        "NOP",
        "HLT",
    ]
    sim.load_assembly(valid_program)
    reports = sim.run_until_halt(max_steps=30)

    assert reports[-1].halted is True
    assert sim.registers.get_gp(2).value == 8
    assert sim.memory.read(60) == 20
    assert sim.cycles == len(reports)
    assert sum(sum(row) for row in sim.grid.snapshot()) > 0


def test_assembler_and_control_unit_errors():
    with pytest.raises(ValidationError):
        assemble_program("not-a-list")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        assemble_program(["BOGUS"])
    with pytest.raises(ValidationError):
        assemble_program(["ADD R0, R1"])
    with pytest.raises(ValidationError):
        assemble_program(["LOAD_IMM R0, foo"])

    sim = SimulationService(ram_size=16)
    sim.memory.write(0, 0xFF)
    with pytest.raises(ValidationError):
        sim.step()

def test_assembler_comments_blank_lines_and_registers():
    program = [
        "",
        "   # full-line comment",
        "LOAD_IMM R0, 0x0A   # hex literal",
        "LOAD_IMM R1, 0b0010",
        "ADD R2, R0, R1",
        "HLT",
    ]
    bytecode = assemble_program(program)
    assert bytecode[0] == 0x02
    assert bytecode[2] == 10
    assert bytecode[4] == 2

    with pytest.raises(ValidationError):
        assemble_program(["LOAD_IMM R999, 1"])


