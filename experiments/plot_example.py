"""Figura de ejemplo: rutas de los cuatro algoritmos sobre un mismo mapa.

Uso:  python experiments/plot_example.py
"""
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

from pathbench.algorithms import ALGORITHMS  # noqa: E402
from pathbench.grid import Grid, count_turns, path_length  # noqa: E402
from pathbench.instances import random_map, sample_pairs  # noqa: E402

COLORS = {"Dijkstra": "#257de0", "A*": "#f47230", "Theta*": "#00b894", "JPS": "#f2a600"}
STYLE = {"Dijkstra": dict(ls=(0, (1, 1.5)), lw=1.6), "A*": dict(ls="-", lw=2.2),
         "Theta*": dict(ls="-", lw=2.2), "JPS": dict(ls=(0, (4, 2)), lw=2.0)}


def main(size=48, density=0.2, seed=7):
    rng = np.random.default_rng(seed)
    arr = random_map(size, density, rng)
    grid = Grid(arr)
    (s, g), = sample_pairs(arr, 1, size * 0.8, rng)[0]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.6))
    for ax, which in zip(axes, [("Dijkstra", "A*", "JPS"), ("A*", "Theta*")]):
        ax.imshow(arr, cmap=ListedColormap(["#ffffff", "#9a9a9a"]), interpolation="nearest")
        for name in which:
            r = ALGORITHMS[name](grid, s, g)
            xs = [p % size for p in r.path]
            ys = [p // size for p in r.path]
            lbl = f"{name}: L = {path_length(grid, r.path):.1f}, giros = {count_turns(grid, r.path)}, N_exp = {r.expanded}"
            ax.plot(xs, ys, color=COLORS[name], label=lbl, **STYLE[name])
            if name == "JPS":
                ax.plot(xs, ys, "D", color=COLORS[name], markersize=3.5,
                        markeredgecolor="white", markeredgewidth=0.5)
        ax.plot(s % size, s // size, "o", color="#191919", markersize=7)
        ax.plot(g % size, g // size, "*", color="#191919", markersize=11)
        ax.set_xticks([]); ax.set_yticks([])
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), fontsize=7.5, frameon=False)
    fig.tight_layout()
    out = os.path.join(ROOT, "results", "figures", "fig2_ejemplo_rutas.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=200, bbox_inches="tight")
    print(out)


if __name__ == "__main__":
    main()
