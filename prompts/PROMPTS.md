# Registro de uso de inteligencia artificial generativa

Este archivo documenta, por transparencia académica, cómo se usó un asistente de
IA generativa (Claude, de Anthropic) durante el proyecto. Las decisiones de
diseño, la revisión de las fuentes y la responsabilidad sobre el contenido son
del equipo.

> **Pendiente para el equipo:** añadir abajo los prompts usados en la primera y
> la segunda entrega (búsqueda de literatura, redacción del estado del arte y de
> la metodología), con la fecha y la herramienta de cada uno.

## Entrega final (2 de diciembre de 2026)

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5, en la extensión de Chrome.

### Prompt 1

> [se adjuntó el archivo `Segunda_entrega_Sistemas_de_busqueda.docx`]
> este es el trabajo que llevamos realizado. sigue:
>
> * Documento completo (resumen, Intro y estado del arte, metodología, resultados, conclusiones y referencias).
> * Repositorio github con codigo y demas (prompts,...)
> * Informe Turniting

### Prompt 2

> tienes acceso a esa ventana para completar lo que necesites. continuemos

### Prompt 3

> puedes activar o conectar claude a github?

### Prompt 4

> realiza el readme y lo que puedas en el github

### Qué hizo el asistente

1. Implementó en Python los cuatro algoritmos (`pathbench/algorithms.py`) sobre
   el modelo de cuadrícula de la Sección 3.1 (`pathbench/grid.py`), con las
   mismas estructuras de datos y el mismo criterio de desempate.
2. Escribió pruebas de correctitud (`tests/`) que comparan el costo de A* y JPS
   con el de Dijkstra y verifican que todas las rutas sean válidas.
3. Ejecutó el diseño experimental de la Tabla 4 (`experiments/run_experiments.py`)
   y el análisis estadístico (`experiments/analyze.py`). Todos los números del
   documento salen de `results/`.
4. Redactó el resumen, la Sección 4 (Resultados) y la Sección 5 (Conclusiones),
   y ajustó la metodología a lo que efectivamente se implementó.
5. Creó el repositorio privado en GitHub y subió desde el navegador el README,
   el código, las pruebas y las tablas de resultados.

### Qué debe revisar el equipo

- Los números del documento frente a `results/report.json`, `results/h1_jps_vs_astar.csv`,
  `results/h2_theta_vs_astar.csv` y `results/complexity.csv`.
- La redacción final, los nombres de los integrantes y la universidad.
- El informe de Turnitin, que se genera con la cuenta institucional del equipo.
