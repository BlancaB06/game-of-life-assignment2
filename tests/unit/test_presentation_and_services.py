from pathlib import Path

from von_neumann_gol.application.simulation_service import SimulationService
from von_neumann_gol.domain.alu import AluOp
from von_neumann_gol.domain.game_of_life import GameOfLifeGrid
from von_neumann_gol.presentation.cli import load_program_lines, main
from von_neumann_gol.presentation.visualizer import render_cpu_summary, render_frame, render_grid_ascii


def test_visualizer_rendering():
    sim = SimulationService(ram_size=32, grid_width=16, grid_height=8)
    summary_before = render_cpu_summary(sim)
    assert "C=0 V=0 Z=0 DBZ=0" in summary_before

    sim.eu.execute_alu_into_reg(AluOp.ADD, 0, 0, 0)
    summary_after = render_cpu_summary(sim)
    assert "Z=1" in summary_after

    ascii_grid = render_grid_ascii([[0, 1], [1, 0]], alive_char="*", dead_char="-")
    assert ascii_grid == "-*\n*-"

    frame = render_frame(sim)
    assert "Cycle=0" in frame


def test_gol_patterns_and_validation():
    grid = GameOfLifeGrid(width=8, height=8)
    blinker = [(1, 0), (1, 1), (1, 2)]
    grid.place_pattern(blinker, origin_x=1, origin_y=1)
    assert grid.get_cell(2, 2) == 1

    grid.step()
    assert grid.get_cell(1, 2) == 1
    assert grid.get_cell(2, 2) == 1
    assert grid.get_cell(3, 2) == 1
    assert grid.get_cell(2, 1) == 0

    grid.clear()
    assert sum(sum(row) for row in grid.snapshot()) == 0

def test_cli_default_and_custom_file(tmp_path: Path, capsys):
    rc = main(["--max-steps", "20"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Halted=True" in out

    asm_file = tmp_path / "sample.asm"
    asm_file.write_text("LOAD_IMM R0, 4\nHLT\n", encoding="utf-8")
    lines = load_program_lines(asm_file)
    assert lines == ["LOAD_IMM R0, 4", "HLT"]

    rc_steps = main(["--program-file", str(asm_file), "--show-each-step", "--max-steps", "5"])
    assert rc_steps == 0
    out_steps = capsys.readouterr().out
    assert "Cycle=1" in out_steps


def test_control_unit_repeated_halt_and_div_by_zero():
    sim = SimulationService(ram_size=32, grid_width=16, grid_height=8)
    sim.load_assembly(["LOAD_IMM R0, 10", "LOAD_IMM R1, 0", "DIV R2, R0, R1", "HLT"])
    reports = sim.run_until_halt(max_steps=10)
    assert any(r.div_by_zero for r in reports)

    # Calling step() after HLT keeps halted=True without advancing PC.
    pc_after_halt = sim.registers.pc.value
    extra = sim.control_unit.step()
    assert extra.halted is True
    assert sim.registers.pc.value == pc_after_halt


import pytest

from von_neumann_gol.domain.validators import ValidationError


def test_gol_validation_errors():
    with pytest.raises(ValidationError):
        GameOfLifeGrid(width=4, height=8)
    with pytest.raises(ValidationError):
        GameOfLifeGrid(width=8, height=200)
    with pytest.raises(ValidationError):
        GameOfLifeGrid(width=True, height=8)  # type: ignore[arg-type]

    grid = GameOfLifeGrid(width=8, height=8)
    with pytest.raises(ValidationError):
        grid.set_cell(8, 0, 1)
    with pytest.raises(ValidationError):
        grid.set_cell(0, 0, 2)
    with pytest.raises(ValidationError):
        grid.set_cell(True, 0, 1)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        grid.place_pattern("not-a-list")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        grid.project_bytes("not-a-list")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        grid.project_bytes([1], row_start=99)
    with pytest.raises(ValidationError):
        grid.project_bytes([300], row_start=0)


def test_simulation_service_run_until_halt_cap():
    sim = SimulationService(ram_size=64, grid_width=32, grid_height=8)
    sim.load_assembly(["NOP", "NOP", "NOP", "HLT"])
    reports = sim.run_until_halt(max_steps=2)
    assert len(reports) == 2
    assert all(not r.halted for r in reports)
