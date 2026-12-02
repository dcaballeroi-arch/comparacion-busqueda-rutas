"""Ejecuta el diseño experimental de la Tabla 4 y guarda resultados por instancia.

Uso:
    python experiments/run_experiments.py --workers 2
    python experiments/run_experiments.py --sizes 64 128 --reps 3   # prueba rápida

Salidas (carpeta results/):
    raw/<tamaño>_<densidad>.csv   una fila por instancia y algoritmo
    instances.csv                  intentos y pares descartados por mapa
    maps/<tamaño>_<densidad>.npz   mapas generados (empaquetados en bits)
    environment.json               equipo y versiones
"""
from __future__ import annotations

import argparse
import csv
import gc
import json
import os
import platform
import statistics
import sys
import time
import tracemalloc
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from pathbench.algorithms import ALGORITHMS  # noqa: E402
from pathbench.grid import Grid, count_turns, path_length  # noqa: E402
from pathbench.instances import random_map, sample_pairs  # noqa: E402

FIELDS = ["size", "density", "map_id", "pair_id", "start", "goal", "n_free",
          "algorithm", "time_ms", "time_ms_min", "expanded", "generated",
          "touched", "memory_kib", "length", "cost", "turns", "optimal_cost"]


def timed(fn, grid, s, g, reps):
    """Una ejecución de calentamiento descartada y `reps` medidas con el GC apagado."""
    fn(grid, s, g)
    times = []
    gc.collect()
    gc.disable()
    try:
        for _ in range(reps):
            t0 = time.perf_counter()
            res = fn(grid, s, g)
            times.append((time.perf_counter() - t0) * 1000.0)
    finally:
        gc.enable()
    return res, statistics.median(times), min(times)


def peak_memory(fn, grid, s, g):
    """Pico de memoria (KiB) de las estructuras de la búsqueda, en una ejecución aparte."""
    gc.collect()
    tracemalloc.start()
    tracemalloc.reset_peak()
    base = tracemalloc.get_traced_memory()[0]
    fn(grid, s, g)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return (peak - base) / 1024.0


def run_config(args):
    size, density, n_maps, n_pairs, reps, out_dir = args
    tag = f"{size}_{int(round(density * 100)):02d}"
    rows, inst_rows, maps = [], [], {}
    for map_id in range(n_maps):
        rng = np.random.default_rng([size, int(round(density * 100)), map_id])
        arr = random_map(size, density, rng)
        maps[f"map{map_id}"] = np.packbits(arr)
        grid = Grid(arr)
        n_free = int((arr == 0).sum())
        pairs, tries, disc = sample_pairs(arr, n_pairs, size / 2, rng)
        inst_rows.append({"size": size, "density": density, "map_id": map_id,
                          "pairs": len(pairs), "tries": tries, "disconnected": disc})
        for pair_id, (s, g) in enumerate(pairs):
            results = {}
            for name, fn in ALGORITHMS.items():
                res, t_med, t_min = timed(fn, grid, s, g, reps)
                mem = peak_memory(fn, grid, s, g)
                results[name] = (res, t_med, t_min, mem)
            opt = results["Dijkstra"][0].cost
            for name, (res, t_med, t_min, mem) in results.items():
                rows.append({
                    "size": size, "density": density, "map_id": map_id,
                    "pair_id": pair_id, "start": s, "goal": g, "n_free": n_free,
                    "algorithm": name, "time_ms": round(t_med, 5),
                    "time_ms_min": round(t_min, 5), "expanded": res.expanded,
                    "generated": res.generated, "touched": res.touched,
                    "memory_kib": round(mem, 3),
                    "length": round(path_length(grid, res.path), 6),
                    "cost": round(res.cost, 6), "turns": count_turns(grid, res.path),
                    "optimal_cost": round(opt, 6),
                })
    os.makedirs(os.path.join(out_dir, "raw"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "maps"), exist_ok=True)
    with open(os.path.join(out_dir, "raw", f"{tag}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(os.path.join(out_dir, "maps", f"{tag}.npz"),
                        shape=np.array([size, size]), **maps)
    return tag, inst_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=int, nargs="+", default=[64, 128, 256, 512])
    ap.add_argument("--densities", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4])
    ap.add_argument("--maps", type=int, default=10)
    ap.add_argument("--pairs", type=int, default=10)
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    a = ap.parse_args()

    # Las configuraciones grandes primero para equilibrar la carga entre procesos
    configs = [(s, d, a.maps, a.pairs, a.reps, a.out)
               for s in sorted(a.sizes, reverse=True) for d in a.densities]
    os.makedirs(a.out, exist_ok=True)
    env = {"python": sys.version, "numpy": np.__version__,
           "platform": platform.platform(), "processor": platform.processor(),
           "cpu_count": os.cpu_count(), "workers": a.workers, "reps": a.reps,
           "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        with open("/proc/cpuinfo") as fh:
            env["cpu_model"] = next(l.split(":", 1)[1].strip()
                                    for l in fh if l.startswith("model name"))
    except (OSError, StopIteration):
        pass
    t0 = time.time()
    all_inst = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for tag, inst in ex.map(run_config, configs):
            all_inst.extend(inst)
            print(f"[{time.time() - t0:7.1f} s] terminado {tag}", flush=True)
    env["elapsed_s"] = round(time.time() - t0, 1)
    with open(os.path.join(a.out, "environment.json"), "w") as fh:
        json.dump(env, fh, indent=2)
    with open(os.path.join(a.out, "instances.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_inst[0].keys()))
        w.writeheader()
        w.writerows(sorted(all_inst, key=lambda r: (r["size"], r["density"], r["map_id"])))


if __name__ == "__main__":
    main()
