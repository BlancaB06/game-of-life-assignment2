from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox

from von_neumann_gol.application.simulation_service import SimulationService
from von_neumann_gol.presentation.cli import DEFAULT_PROGRAM
from von_neumann_gol.presentation.visualizer import render_cpu_summary


class SimulationApp:
    def __init__(self, root: tk.Tk, cell_size: int = 12) -> None:
        self.root = root
        self.root.title("8-bit von Neumann CPU + Game of Life")
        self.cell_size = cell_size
        self.running = False
        self.after_id: str | None = None

        self.sim = SimulationService(ram_size=256, grid_width=64, grid_height=8)
        self.sim.load_assembly(list(DEFAULT_PROGRAM))

        self.status_var = tk.StringVar(value=render_cpu_summary(self.sim))
        tk.Label(root, textvariable=self.status_var, anchor="w", font=("Consolas", 10)).pack(
            fill="x", padx=8, pady=6
        )

        controls = tk.Frame(root)
        controls.pack(fill="x", padx=8)
        tk.Button(controls, text="Step", command=self.step_once).pack(side="left", padx=2)
        self.run_btn = tk.Button(controls, text="Run", command=self.toggle_run)
        self.run_btn.pack(side="left", padx=2)
        tk.Button(controls, text="Reset", command=self.reset_sim).pack(side="left", padx=2)
        tk.Button(controls, text="Load .asm", command=self.load_file).pack(side="left", padx=2)

        self.editor = tk.Text(root, height=8, font=("Consolas", 10))
        self.editor.pack(fill="x", padx=8, pady=6)
        self.editor.insert("1.0", "\n".join(DEFAULT_PROGRAM))

        w = self.sim.grid.width * self.cell_size
        h = self.sim.grid.height * self.cell_size
        self.canvas = tk.Canvas(root, width=w, height=h, bg="#111827")
        self.canvas.pack(padx=8, pady=(0, 8))

        self.redraw()

    def reset_sim(self) -> None:
        self.running = False
        self.run_btn.config(text="Run")
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        lines = self.editor.get("1.0", "end").splitlines()
        self.sim = SimulationService(ram_size=256, grid_width=64, grid_height=8)
        try:
            self.sim.load_assembly(lines)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Assembly Error", str(exc))
            return
        self.redraw()

    def step_once(self) -> None:
        if self.sim.control_unit.halted:
            self.running = False
            self.run_btn.config(text="Run")
            return
        self.sim.step()
        self.redraw()

    def toggle_run(self) -> None:
        self.running = not self.running
        self.run_btn.config(text="Pause" if self.running else "Run")
        if self.running:
            self._tick()

    def _tick(self) -> None:
        if not self.running:
            return
        self.step_once()
        if self.running and not self.sim.control_unit.halted:
            self.after_id = self.root.after(250, self._tick)
        else:
            self.running = False
            self.run_btn.config(text="Run")

    def load_file(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Assembly", "*.asm *.txt"), ("All", "*.*")])
        if not path:
            return
        with open(path, encoding="utf-8") as handle:
            content = handle.read()
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", content)
        self.reset_sim()

    def redraw(self) -> None:
        self.status_var.set(render_cpu_summary(self.sim))
        self.canvas.delete("all")
        snap = self.sim.grid.snapshot()
        for y, row in enumerate(snap):
            for x, cell in enumerate(row):
                if not cell:
                    continue
                if y == 0:
                    color = "#38bdf8"  # proiecție registre
                elif y == 1:
                    color = "#f59e0b"  # proiecție RAM
                else:
                    color = "#22c55e"  # evoluție B3/S23
                x0, y0 = x * self.cell_size, y * self.cell_size
                self.canvas.create_rectangle(
                    x0, y0, x0 + self.cell_size, y0 + self.cell_size,
                    fill=color, outline="#1f2937",
                )


def main() -> int:
    root = tk.Tk()
    SimulationApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())