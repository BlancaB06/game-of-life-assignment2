from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from von_neumann_gol.application.simulation_service import SimulationService
from von_neumann_gol.presentation.visualizer import render_frame

DEFAULT_PROGRAM = [
    "LOAD_IMM R0, 12",
    "LOAD_IMM R1, 8",
    "ADD R2, R0, R1",
    "MOV_MR 60, R2",
    "MOV_RM R3, 60",
    "SUB R0, R2, R1",
    "MUL R0, R3, R1",
    "DIV R1, R0, R3",
    "HLT",
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="von-neumann-gol",
        description="8-bit von Neumann CPU integrated with Conway's Game of Life.",
    )
    parser.add_argument(
        "--program-file",
        type=Path,
        default=None,
        help="Optional path to an assembly file (.asm / .txt). Defaults to built-in demo.",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=50,
        help="Maximum fetch-decode-execute cycles before stopping.",
    )
    parser.add_argument(
        "--ram-size",
        type=int,
        default=256,
        help="RAM size in bytes (1..256).",
    )
    parser.add_argument(
        "--grid-width",
        type=int,
        default=64,
        help="Game of Life grid width (8..128).",
    )
    parser.add_argument(
        "--grid-height",
        type=int,
        default=8,
        help="Game of Life grid height (8..128).",
    )
    parser.add_argument(
        "--show-each-step",
        action="store_true",
        help="Print CPU state and Game of Life grid after every cycle.",
    )
    return parser


def load_program_lines(program_file: Path | None) -> list[str]:
    if program_file is None:
        return list(DEFAULT_PROGRAM)
    content = program_file.read_text(encoding="utf-8")
    return content.splitlines()

def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    lines = load_program_lines(args.program_file)
    sim = SimulationService(
        ram_size=args.ram_size,
        grid_width=args.grid_width,
        grid_height=args.grid_height,
    )
    sim.load_assembly(lines)

    for _ in range(args.max_steps):
        report = sim.step()
        if args.show_each_step:
            print(render_frame(sim))
            print("-" * args.grid_width)
        if report.halted:
            break

    if not args.show_each_step:
        print(render_frame(sim))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())