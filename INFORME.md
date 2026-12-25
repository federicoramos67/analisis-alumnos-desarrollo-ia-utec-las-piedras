# Informe estadístico complementario

## Estadísticos descriptivos

| Grupo | Alumnos | Media (%) | Mediana (%) | DE (p.p.) | Varianza (p.p.²) | Mínimo (%) | Máximo (%) | IQR (p.p.) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| General | 81 | 90,50 | 92,93 | 6,78 | 45,96 | 71,76 | 98,56 | 10,35 |
| Matutino | 42 | 90,51 | 91,47 | 6,18 | 38,17 | 74,93 | 98,56 | 10,48 |
| Vespertino | 39 | 90,49 | 93,58 | 7,37 | 54,35 | 71,76 | 97,95 | 9,29 |

DE = desviación estándar poblacional. IQR = rango intercuartílico (P75 − P25), es decir, la amplitud del 50% central.

## Percentiles generales

| Percentil | Nota (%) |
|---|---:|
| 25 | 85,91 |
| 50 | 92,93 |
| 75 | 96,26 |
| 90 | 97,43 |
| 95 | 97,79 |

El percentil 75 indica el umbral aproximado del cuartil superior; los empates y la interpolación impiden identificar una posición individual a partir del valor.

## Método

1. Extraer las calificaciones y los turnos de la fuente institucional.
2. Validar numeración de filas, rango y consistencia con el total publicado.
3. Agregar frecuencias por intervalos, cuantiles y momentos estadísticos. Descartar identificadores y datos individuales del material versionado.
4. Recalcular distribuciones, porcentajes, medias, varianzas y desviaciones a partir del conjunto agregado. Los cuantiles y extremos son cálculos de origen conservados como estadísticos; no es posible deducirlos exactamente de una tabla de frecuencias agrupada.
5. Validar reconciliación de conteos y cálculos agregados y generar gráficos deterministas.

La varianza poblacional se obtiene de E(X²) − E(X)². El universo analizado es el listado final; no es una muestra aleatoria de toda la población estudiantil de UTEC. Se usan las notas en escala 0–100; las diferencias entre notas se expresan en puntos porcentuales.

**No se realizan pruebas de significancia:** las diferencias de grupos son descriptivas; no existe información suficiente sobre asignación, composición o circunstancias de cada turno.

[Fuente y esquema de datos](data/FUENTES.md) · [Resultados completos en JSON](resultados.json) · [Volver al análisis visual](README.md)
