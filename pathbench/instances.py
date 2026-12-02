"""Generación reproducible de mapas aleatorios y pares inicio-meta."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage

# Bajo la regla de no cortar esquinas, la conectividad de ocho direcciones
# equivale a conectividad 4: un paso diagonal solo es posible si los dos
# pasos ortogonales también lo son. Por eso se etiquetan componentes con
# la estructura en cruz.
_CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])


def random_map(size: int, density: float, rng: np.random.Generator) -> np.ndarray:
    """Mapa size x size con obstáculos aleatorios uniformes de densidad exacta."""
    n = size * size
    k = int(round(density * n))
    flat = np.zeros(n, dtype=np.uint8)
    flat[rng.choice(n, size=k, replace=False)] = 1
    return flat.reshape(size, size)


def sample_pairs(arr: np.ndarray, n_pairs: int, min_dist: float,
                 rng: np.random.Generator, max_tries: int = 200_000):
    """Pares inicio-meta libres, conectados y separados al menos min_dist.

    Devuelve (pares, intentos, desconectados): el cociente desconectados /
    intentos es la fracción de pares descartados por no tener solución.
    """
    H, W = arr.shape
    labels, _ = ndimage.label(arr == 0, structure=_CROSS)
    free = np.flatnonzero(arr.reshape(-1) == 0)
    flat_labels = labels.reshape(-1)
    pairs = []
    tries = disconnected = 0
    while len(pairs) < n_pairs and tries < max_tries:
        s, g = rng.choice(free, size=2, replace=False)
        sx, sy, gx, gy = s % W, s // W, g % W, g // W
        if math.hypot(sx - gx, sy - gy) < min_dist:
            continue  # demasiado cerca: no cuenta como intento con solución o sin ella
        tries += 1
        if flat_labels[s] != flat_labels[g]:
            disconnected += 1
            continue
        pairs.append((int(s), int(g)))
    return pairs, tries, disconnected
