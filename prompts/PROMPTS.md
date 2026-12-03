# Registro de uso de inteligencia artificial generativa

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.
**Fecha:** 2 de diciembre de 2026 (entrega final).

Las decisiones de diseño, la revisión de las fuentes y la responsabilidad sobre
el contenido son del equipo.

## Prompts principales

**1. Desarrollo del trabajo**

> [se adjuntó el archivo `Segunda_entrega_Sistemas_de_busqueda.docx`]
> este es el trabajo que llevamos realizado. sigue:
>
> * Documento completo (resumen, Intro y estado del arte, metodología, resultados, conclusiones y referencias).
> * Repositorio github con codigo y demas (prompts,...)
> * Informe Turniting

**2. Revisión del documento**

> revisa el documento tambien

Las demás interacciones fueron instrucciones operativas (subir archivos,
completar la portada, consultar el estado de la entrega) y no generaron
contenido técnico.

## Uso en el trabajo

1. Implementación de Dijkstra, A*, Theta* y JPS (`pathbench/`) sobre un mismo
   modelo de cuadrícula, con las mismas estructuras de datos y el mismo
   criterio de desempate.
2. Pruebas de correctitud (`tests/`): A* y JPS frente al costo óptimo de
   Dijkstra y validez de todas las rutas.
3. Ejecución del diseño experimental y del análisis estadístico
   (`experiments/`); todos los números del documento salen de `results/`.
4. Borradores del resumen, los resultados y las conclusiones, y ajuste de la
   metodología a lo implementado.
5. Revisión del documento: tiempos verbales, definición del tiempo medido,
   rango de tamaños de mapa y una cita de complejidad.
