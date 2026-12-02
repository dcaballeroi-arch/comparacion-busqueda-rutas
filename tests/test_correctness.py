"""Pruebas de correctitud: optimalidad de Dijkstra, A* y JPS y validez de las rutas.

Ejecutar con:  python -m pytest tests  (o  python tests/test_correctness.py)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pathbench.algorithms import ALGORITHMS  # noqa: E402
from pathbench.grid import Grid, path_is_valid, path_length  # noqa: E402
from pathbench.instances import random_map, sample_pairs  # noqa: E402


def _run_random(n_maps=60, seed=123):
    rng = np.random.default_rng(seed)
    checked = 0
    for m in range(n_maps):
        size = int(rng.choice([16, 24, 32, 48]))
        dens = float(rng.choice([0.1, 0.2, 0.3, 0.4]))
        arr = random_map(size, dens, rng)
        grid = Grid(arr)
        pairs, _, _ = sample_pairs(arr, 5, size / 3, rng)
        for s, g in pairs:
            ref = ALGORITHMS["Dijkstra"](grid, s, g)
            assert ref.found
            for name, fn in ALGORITHMS.items():
                r = fn(grid, s, g)
                assert r.found, (name, m, s, g)
                assert path_is_valid(grid, r.path), (name, m, s, g)
                assert r.path[0] == s and r.path[-1] == g
                L = path_length(grid, r.path)
                assert math.isclose(L, r.cost, rel_tol=1e-9), (name, L, r.cost)
                if name in ("A*", "JPS"):
                    assert math.isclose(r.cost, ref.cost, rel_tol=1e-9), (name, r.cost, ref.cost)
                else:  # Theta*: nunca peor que la ruta óptima en ocho direcciones
                    assert r.cost <= ref.cost + 1e-9, (name, r.cost, ref.cost)
            checked += 1
    return checked


def test_random_instances():
    assert _run_random() > 200


def test_unreachable():
    arr = np.zeros((10, 10), dtype=np.uint8)
    arr[:, 5] = 1
    grid = Grid(arr)
    for name, fn in ALGORITHMS.items():
        assert not fn(grid, grid.idx(0, 0), grid.idx(9, 9)).found, name


def test_no_corner_cutting():
    # Dos obstáculos en diagonal: el paso diagonal entre las celdas libres está prohibido
    arr = np.zeros((3, 3), dtype=np.uint8)
    arr[0, 1] = 1
    arr[1, 0] = 1
    grid = Grid(arr)
    assert not grid.line_of_sight(0, 0, 1, 1)
    for name, fn in ALGORITHMS.items():
        assert not fn(grid, grid.idx(0, 0), grid.idx(2, 2)).found, name


if __name__ == "__main__":
    print("instancias verificadas:", _run_random())
    test_unreachable()
    test_no_corner_cutting()
    print("OK")
