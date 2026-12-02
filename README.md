# Comparación de algoritmos de búsqueda de rutas en cuadrículas

**Dijkstra, A\*, Theta\* y Jump Point Search (JPS)** sobre cuadrículas de ocho
direcciones con costo uniforme (1 ortogonal, √2 diagonal) y sin cortar esquinas.

Proyecto del curso de Inteligencia Artificial — Ingeniería Mecatrónica, Universidad Nacional de Colombia - Sede La paz.
Integrantes: Kevin Andres Trillos Rodriguez, Dainer Armando Caballero Iglesia.

## Resultados principales (1 600 instancias)

| Algoritmo | Tiempo mediano (ms) | Aceleración vs. Dijkstra | Nodos expandidos | Memoria (KiB) | Giros |
|---|---:|---:|---:|---:|---:|
| Dijkstra | 21,82 | 1,00 | 12 832 | 2 582 | 54 |
| A\* | 5,35 | 4,49 | 2 532 | 658 | 54 |
| Theta\* | 10,51 | 2,30 | 2 498 | 651 | 30 |
| JPS | 7,52 | 3,04 | 1 211 | 359 | 55 |

- **H1 (umbral de densidad JPS vs. A\*): no confirmada.** A\* fue más rápido en las 16
  configuraciones (Wilcoxon + Holm, p < 0,001), aunque T(A\*)/T(JPS) subió de 0,54
  (10 % de obstáculos) a 0,91 (40 %). JPS expande la mitad de nodos, pero en Python
  cada celda recorrida en los saltos le cuesta más.
- **H2 (Theta\* más corta con tiempo comparable): parcial.** Rutas 4,0 % más cortas
  y 40 % menos giros, pero 1,86 veces el tiempo de A\*.
- **Escalamiento:** exponente k de T ≈ c·|V|^k entre 0,99 y 1,13 para los cuatro.

![Razón de tiempos A*/JPS según la densidad](results/figures/fig5_rt_jps.png)

![Theta* frente a A*: longitud y tiempo](results/figures/fig6_theta.png)

El documento completo está en [`docs/`](docs/).

## Estructura

```
pathbench/            implementación común
  grid.py             modelo de cuadrícula, vecinos, línea de visión, métricas de ruta
  algorithms.py       Dijkstra, A*, Theta*, JPS
  instances.py        mapas aleatorios y pares inicio–meta reproducibles
experiments/
  run_experiments.py  diseño experimental (Tabla 4 del documento)
  analyze.py          estadística (Wilcoxon, Holm, bootstrap, ajuste log-log) y figuras
  plot_example.py     figura de rutas de ejemplo
tests/                pruebas de correctitud (optimalidad y validez de rutas)
results/              resultados ya calculados
  raw/                una fila por instancia y algoritmo (CSV)
  maps/               mapas usados (bits empaquetados, .npz)
  figures/            figuras del documento
  *.csv, report.json  tablas y resumen del análisis
prompts/PROMPTS.md    registro de uso de IA generativa
docs/                 documento final
```

## Reproducir

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests                              # correctitud (~1 s)
python experiments/run_experiments.py --workers 2   # ~55 min en 2 núcleos
python experiments/analyze.py
python experiments/plot_example.py
```

Prueba rápida: `python experiments/run_experiments.py --sizes 64 128 --reps 3 --out /tmp/prueba`
y luego `PATHBENCH_RESULTS=/tmp/prueba python experiments/analyze.py`.

Cada mapa se genera con la semilla `[tamaño, densidad en %, número de mapa]`, así que
los mapas son idénticos en cualquier equipo; los tiempos absolutos dependerán del equipo.
Los resultados incluidos se obtuvieron con Python 3.13, NumPy 2.5 y SciPy 1.18 en un
Intel Xeon de 2 núcleos (ver `results/environment.json`).

## Uso de los mapas guardados

```python
import numpy as np
z = np.load("results/maps/128_30.npz")
size = int(z["shape"][0])
mapa = np.unpackbits(z["map0"])[: size * size].reshape(size, size)  # 1 = obstáculo
```

## Licencia

MIT (ver `LICENSE`).
