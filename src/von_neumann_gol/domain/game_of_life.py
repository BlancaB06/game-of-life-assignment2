from __future__ import annotations

from von_neumann_gol.domain.validators import ValidationError, validate_byte


class GameOfLifeGrid:
    """2D Conway's Game of Life grid (B3/S23) with deterministic CPU state projection."""

    def __init__(self, width: int = 32, height: int = 16) -> None:
        self.width = self._validate_dimension(width, "width")
        self.height = self._validate_dimension(height, "height")
        self._grid: list[list[int]] = [[0] * self.width for _ in range(self.height)]

    @staticmethod
    def _validate_dimension(value: int, name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or not (8 <= value <= 128):
            raise ValidationError(f"{name} must be an integer in [8, 128], got {value!r}.")
        return value

    def _validate_coords(self, x: int, y: int) -> tuple[int, int]:
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, int) or not isinstance(y, int):
            raise ValidationError("Coordinates must be integers.")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValidationError(f"Coordinates ({x}, {y}) out of bounds for {self.width}x{self.height}.")
        return x, y
    def set_cell(self, x: int, y: int, alive: int) -> None:
        cx, cy = self._validate_coords(x, y)
        if isinstance(alive, bool) or alive not in (0, 1):
            raise ValidationError(f"alive must be 0 or 1, got {alive!r}.")
        self._grid[cy][cx] = alive

    def get_cell(self, x: int, y: int) -> int:
        cx, cy = self._validate_coords(x, y)
        return self._grid[cy][cx]

    def clear(self) -> None:
        self._grid = [[0] * self.width for _ in range(self.height)]

    def place_pattern(self, pattern: list[tuple[int, int]], origin_x: int = 0, origin_y: int = 0) -> None:
        if not isinstance(pattern, list):
            raise ValidationError("pattern must be a list of (x, y) coordinates.")
        for dx, dy in pattern:
            self.set_cell(origin_x + dx, origin_y + dy, 1)
    def _live_neighbors(self, x: int, y: int) -> int:
        count = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx = (x + dx) % self.width
                ny = (y + dy) % self.height
                count += self._grid[ny][nx]
        return count

    def step(self) -> None:
        next_grid = [[0] * self.width for _ in range(self.height)]
        for y in range(self.height):
            for x in range(self.width):
                neighbors = self._live_neighbors(x, y)
                cell = self._grid[y][x]
                if cell == 1 and neighbors in (2, 3):
                    next_grid[y][x] = 1
                elif cell == 0 and neighbors == 3:
                    next_grid[y][x] = 1
        self._grid = next_grid