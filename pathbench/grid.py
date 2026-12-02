"""Modelo de cuadrícula común a los cuatro algoritmos.

El mapa es una matriz binaria M (H x W): 1 = obstáculo, 0 = libre.
Los nodos se indexan como idx = y * W + x. Vecindad de ocho direcciones,
costo 1 ortogonal y sqrt(2) diagonal, sin cortar esquinas: un movimiento
diagonal solo se permite si las dos celdas ortogonales adyacentes están libres.
"""
from __future__ import annotations

import math

import numpy as np

SQRT2 = math.sqrt(2.0)


class Grid:
    """Cuadrícula de ocupación con acceso rápido desde Python puro."""

    __slots__ = ("H", "W", "N", "blocked", "array")

    def __init__(self, array: np.ndarray):
        arr = np.asarray(array, dtype=np.uint8)
        if arr.ndim != 2:
            raise ValueError("el mapa debe ser una matriz 2D")
        self.array = arr
        self.H, self.W = arr.shape
        self.N = self.H * self.W
        # bytes planos: acceso O(1) mucho más rápido que indexar NumPy desde Python
        self.blocked = arr.reshape(-1).tobytes()

    def is_free(self, x: int, y: int) -> bool:
        return 0 <= x < self.W and 0 <= y < self.H and not self.blocked[y * self.W + x]

    def idx(self, x: int, y: int) -> int:
        return y * self.W + x

    def xy(self, idx: int) -> tuple[int, int]:
        return idx % self.W, idx // self.W

    def neighbors(self, idx: int):
        """Vecinos en ocho direcciones sin cortar esquinas: lista de (idx, costo)."""
        W, H, b = self.W, self.H, self.blocked
        x = idx % W
        y = idx // W
        out = []
        n = e = s = w = False
        if y > 0 and not b[idx - W]:
            n = True
            out.append((idx - W, 1.0))
        if y < H - 1 and not b[idx + W]:
            s = True
            out.append((idx + W, 1.0))
        if x > 0 and not b[idx - 1]:
            w = True
            out.append((idx - 1, 1.0))
        if x < W - 1 and not b[idx + 1]:
            e = True
            out.append((idx + 1, 1.0))
        if n and w and not b[idx - W - 1]:
            out.append((idx - W - 1, SQRT2))
        if n and e and not b[idx - W + 1]:
            out.append((idx - W + 1, SQRT2))
        if s and w and not b[idx + W - 1]:
            out.append((idx + W - 1, SQRT2))
        if s and e and not b[idx + W + 1]:
            out.append((idx + W + 1, SQRT2))
        return out

    def line_of_sight(self, x0: int, y0: int, x1: int, y1: int) -> bool:
        """Línea de visión entre centros de celda (recorrido supercover de Bresenham).

        Recorre todas las celdas que toca el segmento. Si el segmento pasa
        exactamente por una esquina, exige que las dos celdas ortogonales estén
        libres, de modo que Theta* respeta la misma regla de no cortar esquinas.
        """
        W, b = self.W, self.blocked
        dx = x1 - x0
        dy = y1 - y0
        nx = dx if dx >= 0 else -dx
        ny = dy if dy >= 0 else -dy
        sx = 1 if dx > 0 else -1
        sy = 1 if dy > 0 else -1
        x, y = x0, y0
        ix = iy = 0
        while ix < nx or iy < ny:
            d = (1 + 2 * ix) * ny - (1 + 2 * iy) * nx
            if d == 0:
                if b[y * W + x + sx] or b[(y + sy) * W + x]:
                    return False
                x += sx
                y += sy
                ix += 1
                iy += 1
            elif d < 0:
                x += sx
                ix += 1
            else:
                y += sy
                iy += 1
            if b[y * W + x]:
                return False
        return True


def octile(dx: int, dy: int) -> float:
    """Distancia octil, ecuación (3)."""
    if dx < 0:
        dx = -dx
    if dy < 0:
        dy = -dy
    if dx > dy:
        return dx + (SQRT2 - 1.0) * dy
    return dy + (SQRT2 - 1.0) * dx


def path_length(grid: Grid, path: list[int]) -> float:
    """Longitud euclidiana de la polilínea, ecuación (2)."""
    W = grid.W
    total = 0.0
    for a, c in zip(path, path[1:]):
        total += math.hypot(a % W - c % W, a // W - c // W)
    return total


def count_turns(grid: Grid, path: list[int]) -> int:
    """Número de cambios de dirección entre segmentos consecutivos (G)."""
    W = grid.W
    pts = [(p % W, p // W) for p in path]
    turns = 0
    prev = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        g = math.gcd(abs(dx), abs(dy)) or 1
        d = (dx // g, dy // g)
        if prev is not None and d != prev:
            turns += 1
        prev = d
    return turns


def path_is_valid(grid: Grid, path: list[int]) -> bool:
    """Comprueba que cada segmento tenga línea de visión libre (sin cortar esquinas)."""
    if not path:
        return False
    W = grid.W
    for a, c in zip(path, path[1:]):
        if not grid.line_of_sight(a % W, a // W, c % W, c // W):
            return False
    return not grid.blocked[path[0]] and not grid.blocked[path[-1]]
