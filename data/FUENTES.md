# Fuente y tratamiento de los datos

**Fuente primaria:** documento «Resultados Certificado en Desarrollo de Soluciones Digitales con IA», UTEC, promedios finales al 18/12/2026 con proyecto final incluido. Contexto de Las Piedras indicado por el autor del proyecto. El PDF posee nombres y documentos de identidad; no se distribuye aquí.

Se cotejaron las 81 filas por numeración, turno y validez de nota. No se usó el resumen de Gemini como fuente primaria. La tasa publicada corresponde exclusivamente a las 81 personas listadas, no a todos los inscriptos ni a la retención.

## Archivos que sí se comparten

- `distribucion.csv`: conteos de alumnos por intervalos. Los intervalos son cerrados a izquierda y abiertos a derecha, salvo el último, que incluye 100. Para los turnos se agrupa todo lo inferior a 90 para evitar publicar celdas pequeñas.
- `momentos.csv`: cantidad, suma de calificaciones en centésimas de punto porcentual y suma de sus cuadrados por turno. Permiten calcular la media, varianza y desviación poblacional exactas sin notas individuales. Las sumas fueron reconciliadas con las estadísticas obtenidas de la extracción inicial.
- `cuantiles.csv`: cuantiles tipo 7 y extremos calculados sobre las notas originales antes de descartar los registros individuales. Son **estadísticas de origen**, no datos de cada persona. No es posible reconstruir ni recalcular exactamente esos cuantiles con los intervalos agrupados.
- `umbrales.csv`: número de personas que alcanzaron determinados niveles, incluyendo 97%, calculado en el origen. El código contrasta con los intervalos los umbrales coincidentes (70, 80, 90 y 95).

Por privacidad se excluyen registros individuales, identificadores, nombres, ranking nominal y el PDF. Los intervalos no son un dataset sintético y no deben expandirse en notas inventadas.

La reproducción de los gráficos y cálculos derivados es posible con los archivos CSV incluidos, sin acceso a la fuente privada. Una auditoría independiente de la extracción original sí requeriría acceso institucional autorizado.
