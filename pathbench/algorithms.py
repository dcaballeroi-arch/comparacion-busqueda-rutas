"""Dijkstra, A*, Theta* y Jump Point Search sobre la misma cuadrícula.

Todos comparten: el modelo Grid, la lista abierta (montículo binario de heapq
con eliminación perezosa), diccionarios para g y padre, y el criterio de
desempate (a igual f, menor h; después, orden de inserción).

Cada función devuelve un SearchResult con la ruta (lista de índices de nodos
que forman la polilínea), su costo y los contadores de nodos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from heapq import heappop, heappush

from .grid import SQRT2, Grid, octile


@dataclass
class SearchResult:
    path: list[int] = field(default_factory=list)
    cost: float = math.inf
    expanded: int = 0     # N_exp: nodos extraídos de la lista abierta y procesados
    generated: int = 0    # N_gen: inserciones en la lista abierta
    touched: int = 0      # celdas examinadas (solo informativo; relevante en JPS)

    @property
    def found(self) -> bool:
        return bool(self.path)


def _reconstruct(parent: dict, goal: int) -> list[int]:
    path = [goal]
    node = goal
    while parent[node] != node:
        node = parent[node]
        path.append(node)
    path.reverse()
    return path


# ---------------------------------------------------------------------------
# Dijkstra y A* (mismo código; Dijkstra = heurística nula)
# ---------------------------------------------------------------------------

def _best_first(grid: Grid, start: int, goal: int, use_heuristic: bool) -> SearchResult:
    W = grid.W
    gx, gy = goal % W, goal // W
    neighbors = grid.neighbors
    res = SearchResult()

    if use_heuristic:
        def h(n):
            return octile(n % W - gx, n // W - gy)
    else:
        def h(n):
            return 0.0

    g = {start: 0.0}
    parent = {start: start}
    closed = set()
    counter = 0
    h0 = h(start)
    open_heap = [(h0, h0, counter, start)]
    res.generated = 1
    while open_heap:
        f, hn, _, node = heappop(open_heap)
        if node in closed:
            continue
        closed.add(node)
        res.expanded += 1
        if node == goal:
            res.path = _reconstruct(parent, goal)
            res.cost = g[goal]
            return res
        gn = g[node]
        for nb, c in neighbors(node):
            res.touched += 1
            if nb in closed:
                continue
            ng = gn + c
            if ng < g.get(nb, math.inf):
                g[nb] = ng
                parent[nb] = node
                hv = h(nb)
                counter += 1
                heappush(open_heap, (ng + hv, hv, counter, nb))
                res.generated += 1
    return res


def dijkstra(grid: Grid, start: int, goal: int) -> SearchResult:
    """Dijkstra [1]: orden por g(n); desempate por orden de inserción."""
    return _best_first(grid, start, goal, use_heuristic=False)


def astar(grid: Grid, start: int, goal: int) -> SearchResult:
    """A* [2] con heurística octil (admisible y consistente en este grafo)."""
    return _best_first(grid, start, goal, use_heuristic=True)


# ---------------------------------------------------------------------------
# Theta* básico [15]
# ---------------------------------------------------------------------------

def theta_star(grid: Grid, start: int, goal: int) -> SearchResult:
    """Theta* básico con heurística euclidiana y línea de visión supercover."""
    W = grid.W
    gx, gy = goal % W, goal // W
    neighbors = grid.neighbors
    los = grid.line_of_sight
    hypot = math.hypot
    res = SearchResult()

    g = {start: 0.0}
    parent = {start: start}
    closed = set()
    counter = 0
    h0 = hypot(start % W - gx, start // W - gy)
    open_heap = [(h0, h0, counter, start)]
    res.generated = 1
    while open_heap:
        f, hn, _, node = heappop(open_heap)
        if node in closed:
            continue
        closed.add(node)
        res.expanded += 1
        if node == goal:
            res.path = _reconstruct(parent, goal)
            res.cost = g[goal]
            return res
        p = parent[node]
        px, py = p % W, p // W
        gp = g[p]
        gn = g[node]
        for nb, c in neighbors(node):
            res.touched += 1
            if nb in closed:
                continue
            nx, ny = nb % W, nb // W
            if p != node and los(px, py, nx, ny):
                cand_g = gp + hypot(px - nx, py - ny)
                cand_p = p
            else:
                cand_g = gn + c
                cand_p = node
            if cand_g < g.get(nb, math.inf):
                g[nb] = cand_g
                parent[nb] = cand_p
                hv = hypot(nx - gx, ny - gy)
                counter += 1
                heappush(open_heap, (cand_g + hv, hv, counter, nb))
                res.generated += 1
    return res


# ---------------------------------------------------------------------------
# Jump Point Search [16], variante de ocho direcciones sin cortar esquinas
# ---------------------------------------------------------------------------

def jps(grid: Grid, start: int, goal: int) -> SearchResult:
    """Jump Point Search con poda de vecinos y saltos rectos/diagonales.

    Variante para movimiento diagonal solo sin obstáculos ortogonales
    (sin cortar esquinas), que es la regla común a los cuatro algoritmos.
    Implementación iterativa de los saltos.
    """
    W, H, b = grid.W, grid.H, grid.blocked
    gx, gy = goal % W, goal // W
    res = SearchResult()
    touched = 0

    def free(x, y):
        return 0 <= x < W and 0 <= y < H and not b[y * W + x]

    def jump_straight(x, y, dx, dy):
        """Salto recto desde (x, y) en dirección (dx, dy); (x, y) ya fue avanzado."""
        nonlocal touched
        while True:
            touched += 1
            if not free(x, y):
                return None
            if x == gx and y == gy:
                return (x, y)
            if dx != 0:
                if (free(x, y - 1) and not free(x - dx, y - 1)) or \
                   (free(x, y + 1) and not free(x - dx, y + 1)):
                    return (x, y)
            else:
                if (free(x - 1, y) and not free(x - 1, y - dy)) or \
                   (free(x + 1, y) and not free(x + 1, y - dy)):
                    return (x, y)
            x += dx
            y += dy

    def jump_diagonal(x, y, dx, dy):
        nonlocal touched
        while True:
            touched += 1
            if not free(x, y):
                return None
            if x == gx and y == gy:
                return (x, y)
            if jump_straight(x + dx, y, dx, 0) is not None or \
               jump_straight(x, y + dy, 0, dy) is not None:
                return (x, y)
            if free(x + dx, y) and free(x, y + dy):
                x += dx
                y += dy
            else:
                return None

    def jump(x, y, dx, dy):
        if dx != 0 and dy != 0:
            return jump_diagonal(x, y, dx, dy)
        return jump_straight(x, y, dx, dy)

    def pruned_dirs(x, y, px, py):
        """Direcciones de los vecinos naturales y forzados (poda de JPS)."""
        if px is None:
            dirs = []
            fn = free(x, y - 1); fs = free(x, y + 1); fw = free(x - 1, y); fe = free(x + 1, y)
            if fn: dirs.append((0, -1))
            if fs: dirs.append((0, 1))
            if fw: dirs.append((-1, 0))
            if fe: dirs.append((1, 0))
            if fn and fw and free(x - 1, y - 1): dirs.append((-1, -1))
            if fn and fe and free(x + 1, y - 1): dirs.append((1, -1))
            if fs and fw and free(x - 1, y + 1): dirs.append((-1, 1))
            if fs and fe and free(x + 1, y + 1): dirs.append((1, 1))
            return dirs
        dx = (x > px) - (x < px)
        dy = (y > py) - (y < py)
        dirs = []
        if dx != 0 and dy != 0:
            fv = free(x, y + dy)
            fh = free(x + dx, y)
            if fv: dirs.append((0, dy))
            if fh: dirs.append((dx, 0))
            if fv and fh and free(x + dx, y + dy): dirs.append((dx, dy))
        elif dx != 0:
            fnext = free(x + dx, y)
            ftop = free(x, y - 1)
            fbot = free(x, y + 1)
            if fnext:
                dirs.append((dx, 0))
                if ftop and free(x + dx, y - 1): dirs.append((dx, -1))
                if fbot and free(x + dx, y + 1): dirs.append((dx, 1))
            if ftop: dirs.append((0, -1))
            if fbot: dirs.append((0, 1))
        else:
            fnext = free(x, y + dy)
            fl = free(x - 1, y)
            fr = free(x + 1, y)
            if fnext:
                dirs.append((0, dy))
                if fl and free(x - 1, y + dy): dirs.append((-1, dy))
                if fr and free(x + 1, y + dy): dirs.append((1, dy))
            if fl: dirs.append((-1, 0))
            if fr: dirs.append((1, 0))
        return dirs

    g = {start: 0.0}
    parent = {start: start}
    closed = set()
    counter = 0
    sx, sy = start % W, start // W
    h0 = octile(sx - gx, sy - gy)
    open_heap = [(h0, h0, counter, start)]
    res.generated = 1
    while open_heap:
        f, hn, _, node = heappop(open_heap)
        if node in closed:
            continue
        closed.add(node)
        res.expanded += 1
        if node == goal:
            res.path = _reconstruct(parent, goal)
            res.cost = g[goal]
            res.touched = touched
            return res
        x, y = node % W, node // W
        p = parent[node]
        if p == node:
            px = py = None
        else:
            px, py = p % W, p // W
        gn = g[node]
        for dx, dy in pruned_dirs(x, y, px, py):
            jp = jump(x + dx, y + dy, dx, dy)
            if jp is None:
                continue
            jx, jy = jp
            nb = jy * W + jx
            if nb in closed:
                continue
            ng = gn + octile(jx - x, jy - y)
            if ng < g.get(nb, math.inf):
                g[nb] = ng
                parent[nb] = node
                hv = octile(jx - gx, jy - gy)
                counter += 1
                heappush(open_heap, (ng + hv, hv, counter, nb))
                res.generated += 1
    res.touched = touched
    return res


ALGORITHMS = {
    "Dijkstra": dijkstra,
    "A*": astar,
    "Theta*": theta_star,
    "JPS": jps,
}
