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

import tkinter as tk
from von_neumann_gol.presentation import gui as gui_module


class _DummyVar:
    def __init__(self, value: str = "") -> None:
        self.value = value

    def set(self, value: str) -> None:
        self.value = value


class _DummyWidget:
    def __init__(self, *args, **kwargs) -> None:
        self.kwargs = kwargs
        self.text = ""

    def pack(self, *args, **kwargs) -> None:
        return None

    def config(self, **kwargs) -> None:
        self.kwargs.update(kwargs)

    def delete(self, *args) -> None:
        self.text = ""

    def insert(self, _idx, text: str) -> None:
        self.text += text

    def get(self, *args) -> str:
        return self.text


class _DummyCanvas(_DummyWidget):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.rects: list[tuple] = []

    def create_rectangle(self, *coords, **kwargs) -> None:
        self.rects.append((coords, kwargs))


class _DummyRoot:
    def __init__(self) -> None:
        self.title_text = ""
        self.after_calls: list[tuple[int, object]] = []
        self.cancelled: list[str] = []
        self.mainloop_called = False

    def title(self, text: str) -> None:
        self.title_text = text

    def after(self, ms: int, cb) -> str:
        token = f"after-{len(self.after_calls)}"
        self.after_calls.append((ms, cb))
        return token

    def after_cancel(self, token: str) -> None:
        self.cancelled.append(token)

    def mainloop(self) -> None:
        self.mainloop_called = True


def _patch_tk(monkeypatch, selected_file: str = ""):
    errors: list[tuple[str, str]] = []
    monkeypatch.setattr(tk, "StringVar", lambda value="": _DummyVar(value))
    monkeypatch.setattr(tk, "Label", _DummyWidget)
    monkeypatch.setattr(tk, "Frame", _DummyWidget)
    monkeypatch.setattr(tk, "Button", _DummyWidget)
    monkeypatch.setattr(tk, "Text", _DummyWidget)
    monkeypatch.setattr(tk, "Canvas", _DummyCanvas)
    monkeypatch.setattr(gui_module.filedialog, "askopenfilename", lambda **kwargs: selected_file)
    monkeypatch.setattr(
        gui_module.messagebox,
        "showerror",
        lambda title, msg: errors.append((title, msg)),
    )
    return errors


def test_gui_controls_reset_and_load_file(monkeypatch, tmp_path: Path):
    asm_path = tmp_path / "prog.asm"
    asm_path.write_text("LOAD_IMM R0, 5\nHLT\n", encoding="utf-8")
    errors = _patch_tk(monkeypatch, selected_file=str(asm_path))

    root = _DummyRoot()
    app = gui_module.SimulationApp(root, cell_size=8)
    assert len(app.canvas.rects) > 0

    app.step_once()
    assert app.sim.cycles == 1

    app.toggle_run()
    assert app.running is True
    assert app.sim.cycles == 2
    app._tick()
    assert app.sim.cycles == 3

    app.reset_sim()
    assert app.sim.cycles == 0
    assert app.running is False

    app.load_file()
    assert "LOAD_IMM R0, 5" in app.editor.text
    assert app.sim.cycles == 0

    reports = app.sim.run_until_halt(max_steps=50)
    assert reports[-1].halted is True
    app.running = True
    app.step_once()
    assert app.running is False

    app.editor.delete("1.0", "end")
    app.editor.insert("1.0", "INVALID_OP")
    app.reset_sim()
    assert len(errors) == 1


def test_gui_load_cancel_and_main(monkeypatch):
    _patch_tk(monkeypatch, selected_file="")
    created: list[_DummyRoot] = []

    def _make_root():
        r = _DummyRoot()
        created.append(r)
        return r

    monkeypatch.setattr(tk, "Tk", _make_root)
    assert gui_module.main() == 0
    assert created[0].mainloop_called is True

def test_gui_tick_inactive_and_auto_stop_on_halt(monkeypatch):
    _patch_tk(monkeypatch, selected_file="")
    root = _DummyRoot()
    app = gui_module.SimulationApp(root, cell_size=8)

    # Ramura _tick() când simularea nu rulează (73->exit / 78)
    app.running = False
    before_calls = len(root.after_calls)
    app._tick()
    assert len(root.after_calls) == before_calls

    # Ramura _tick() care rulează până la HLT și oprește automat (83-84)
    app.running = True
    app.run_btn.config(text="Pause")
    for _ in range(25):
        if not app.running:
            break
        app._tick()

    assert app.sim.control_unit.halted is True
    assert app.running is False
    assert app.run_btn.kwargs["text"] == "Run"


def test_gui_load_file_cancelled_keeps_editor(monkeypatch):
    _patch_tk(monkeypatch, selected_file="")
    root = _DummyRoot()
    app = gui_module.SimulationApp(root, cell_size=8)

    original = app.editor.text
    cycles_before = app.sim.cycles
    app.load_file()

    assert app.editor.text == original
    assert app.sim.cycles == cycles_before


def test_cli_main_with_max_steps_arg(monkeypatch, capsys):
    from von_neumann_gol.presentation import cli as cli_module

    monkeypatch.setattr(
        "sys.argv",
        ["cli.py", "--max-steps", "1"],
    )
    rc = cli_module.main()
    captured = capsys.readouterr()

    assert rc == 0
    assert "Cycle=" in captured.out
