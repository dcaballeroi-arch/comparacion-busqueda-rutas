# Registro de uso de inteligencia artificial generativa

Este archivo documenta, por transparencia académica, cómo se usó un asistente de
IA generativa (Claude, de Anthropic) durante el proyecto. Las decisiones de
diseño, la revisión de las fuentes y la responsabilidad sobre el contenido son
del equipo.

El archivo tiene dos partes: la sección 1 transcribe los prompts que se usaron
realmente; la sección 2 reúne prompts sugeridos para revisar el trabajo, que se
dejan como plantillas y **no** se usaron salvo que se indique lo contrario.

> **Pendiente para el equipo:** añadir los prompts usados en la primera y la
> segunda entrega (búsqueda de literatura, redacción del estado del arte y de la
> metodología), con la fecha y la herramienta de cada uno.

## 1. Prompts usados en la entrega final (2 de diciembre de 2026)

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5, en la extensión de
Chrome y en la aplicación de escritorio enlazada al computador del equipo.

### 1.1. Desarrollo del trabajo

**Prompt 1**

> [se adjuntó el archivo `Segunda_entrega_Sistemas_de_busqueda.docx`]
> este es el trabajo que llevamos realizado. sigue:
>
> * Documento completo (resumen, Intro y estado del arte, metodología, resultados, conclusiones y referencias).
> * Repositorio github con codigo y demas (prompts,...)
> * Informe Turniting

**Prompt 2**

> tienes acceso a esa ventana para completar lo que necesites. continuemos

### 1.2. Repositorio

**Prompt 3**

> puedes activar o conectar claude a github?

**Prompt 4**

> realiza el readme y lo que puedas en el github

**Prompt 5**

> listo revisa

### 1.3. Revisión del documento y datos de portada

**Prompt 6**

> guiame para remplazar los nombres

**Prompt 7**

> donde esta el documento?

**Prompt 8**

> ahora puedes manipular el pc?

**Prompt 9**

> entonces que queda faltando?

**Prompt 10**

> revisa el documento tambien

**Prompt 11**

> nombres: Kevin andres Trillos R0driguez, Dainer Armando Caballero Iglesia.
> programa y universidad: Ingenieria Mecatronica, Universidad Nacional de
> Colombia sede de La Paz

**Prompt 12**

> elimina entrega final de los documentos

### 1.4. Informe de Turnitin

**Prompt 13**

> como podemos hacer el informe de turnitin

**Prompt 14**

> estoy en una pagina para hacer el informe de turnitin pero no se como bajar
> la entrega anterior que hice del trabajo para subir o actualizar con el
> actual trabajo (moodle)

**Prompt 15**

> revisalo e intenta hacerlo

**Prompt 16**

> ya intentalo

**Prompt 17**

> ya hice la carga revisa

**Prompt 18**

> revisalo nuevamente

**Prompt 19**

> ya esta todo?

**Prompt 20**

> agrega algunos prompts como revisor y no se que otro sugieres

### 1.5. Qué hizo el asistente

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
   el código, las pruebas y las tablas de resultados; los archivos binarios los
   subió el equipo.
6. Revisó el documento completo (prompt 10) y corrigió frases que seguían en
   tiempo futuro, la definición del tiempo medido (tiempo de reloj, no de CPU),
   el rango de tamaños de mapa y una cita de complejidad mal atribuida.
7. Puso los nombres, el programa y la universidad en la portada y la licencia, y
   quitó «Entrega final» de la portada.
8. Reemplazó en Turnitin (micampus) la entrega anterior por el documento final;
   el reporte dio 11 % de similitud.

### 1.6. Qué debe revisar el equipo

- Los números del documento frente a `results/report.json`, `results/h1_jps_vs_astar.csv`,
  `results/h2_theta_vs_astar.csv` y `results/complexity.csv`.
- La redacción final y la sección sobre el uso de herramientas de IA del documento.
- Las celdas «n.d.» de la Tabla 1 y la referencia [17], que es un preprint.

## 2. Prompts sugeridos para revisar el trabajo (plantillas, no usados)

Estos prompts sirven para pedir a un asistente de IA una revisión crítica antes
de entregar o sustentar. Si el equipo usa alguno, debe moverlo a la sección 1
con la fecha y la herramienta.

### 2.1. Revisor de un congreso

> Actúa como revisor de un congreso de robótica e inteligencia artificial.
> Lee el documento adjunto y entrega: (1) un resumen de la contribución en tres
> líneas, (2) las tres debilidades principales, (3) las preguntas que harías a
> los autores, (4) si las conclusiones se apoyan en los resultados y (5) una
> recomendación (aceptar, revisión menor, revisión mayor o rechazar) con su
> justificación. Sé exigente y concreto: cita la sección o la tabla.

### 2.2. Revisor de la metodología y la estadística

> Revisa la Sección 3 y la Sección 4 del documento adjunto como un estadístico.
> ¿Son adecuadas la prueba de Wilcoxon pareada, la corrección de Holm y los
> intervalos bootstrap para estos datos? ¿Hay dependencia entre instancias del
> mismo mapa que debería considerarse? ¿El margen de comparabilidad [0,8; 1,25]
> está justificado? Propón cambios concretos.

### 2.3. Revisor de amenazas a la validez

> Enumera las amenazas a la validez interna, externa y de constructo de este
> experimento (implementación en Python, mapas aleatorios uniformes, dos
> procesos en paralelo, criterio de desempate, medición de memoria con
> tracemalloc). Para cada una, di si el documento la reconoce y cómo podría
> mitigarse.

### 2.4. Revisor de código y reproducibilidad

> Revisa el repositorio como si fueras a reproducir los resultados. ¿El README
> basta para instalar y ejecutar todo? ¿Hay errores en la implementación de JPS
> o de la línea de visión de Theta*? ¿Las pruebas cubren los casos límite?
> Entrega una lista priorizada de problemas con el archivo y la línea.

### 2.5. Verificador de referencias

> Para cada referencia de la lista, verifica con el DOI que los autores, el
> año, la revista y las páginas sean correctos, y que lo que el texto le
> atribuye aparezca en el artículo. Marca las afirmaciones que no puedas
> verificar.

### 2.6. Revisor de redacción

> Revisa el documento en español académico: claridad, frases demasiado largas,
> repeticiones, coherencia de tiempos verbales y consistencia de términos
> (por ejemplo, «nodos expandidos», «densidad de obstáculos»). No cambies el
> contenido técnico; propón las correcciones en una tabla.

### 2.7. Preparación de la sustentación

> Actúa como jurado de la sustentación de este proyecto. Hazme diez preguntas
> difíciles sobre las decisiones de diseño, los resultados de H1 y H2 y las
> limitaciones, de una en una, y evalúa mis respuestas.

### 2.8. Resumen para la presentación

> Resume los resultados del documento en cinco diapositivas para una
> presentación de diez minutos: título, problema y objetivos, metodología,
> resultados principales (con la cifra clave de cada uno) y conclusiones.
