# Resultados de alumnos | UTEC en datos

**¿Qué nos dicen las calificaciones finales del Certificado en Desarrollo de Soluciones Digitales con IA?**

Un análisis descriptivo de 81 estudiantes del curso en Las Piedras, con resultados finales al 18 de diciembre de 2026. Buscamos entender dónde se concentraron las calificaciones, cómo se comparan los turnos y qué referencias permiten interpretar una nota sin convertir el estudio en un ranking de personas.

## ¿Cómo se distribuyeron las notas?

![Distribución de calificaciones](assets/01-distribucion.svg)

Los 81 alumnos del listado alcanzaron el mínimo de aprobación (70%). **49 de 81 (60,5%) obtuvieron 90% o más** y **30 de 81 (37,0%) alcanzaron 95%**. Solo siete quedaron por debajo de 80%. Estas cifras describen los resultados publicados; no informan cuántas personas se inscribieron inicialmente, abandonaron o no aparecen en el documento.

## ¿Se parece el rendimiento de los dos turnos?

![Comparación de los turnos](assets/02-turnos.svg)

Los turnos matutino (42 alumnos) y vespertino (39 alumnos) tienen medias casi idénticas: **90,51% y 90,49%**. Sin embargo, el 47,6% del matutino (20 de 42) y el 30,8% del vespertino (12 de 39) quedaron por debajo de 90%. Quince alumnos de cada turno alcanzaron 95%: por el distinto tamaño de los grupos, representan 35,7% y 38,5%, respectivamente.

No es válido concluir que un turno es mejor: no observamos asistencia, antecedentes, dificultades individuales ni condiciones de evaluación.

## ¿La media resume bien lo que ocurrió?

![Comparación de la dispersión de calificaciones](assets/03-dispersion.svg)

La media casi empata, pero la mediana matutina fue **91,47%** y la vespertina **93,58%**. A la vez, la desviación poblacional es mayor en el vespertino (7,37 frente a 6,18 puntos porcentuales). La media no captura toda la variabilidad de las notas.

## ¿Cómo interpretar una calificación alta?

![Umbrales y percentiles](assets/04-umbrales.svg)

Un 95% es una nota alta en términos absolutos, pero 30 de los 81 alumnos llegaron a ese umbral. La mediana de 92,93% marca el centro de la distribución observada; el percentil 75 es 96,26%. Estos valores ayudan a contextualizar una nota, **sin identificar ni comparar personas concretas**. Los empates y la concentración de calificaciones hacen que el percentil no sea lo mismo que una posición exacta de ranking.

## Qué puede aportar a UTEC

| Pregunta | Hallazgo | Uso posible |
|---|---|---|
| ¿Se alcanza el criterio de aprobación? | 81/81 en el listado | Contrastar con inscriptos y egresados para conocer retención. |
| ¿Dónde se concentran las notas? | 49/81 alcanzan 90%; 7 quedan por debajo de 80% | Revisar la distribución con más detalle y ofrecer apoyos donde correspondan. |
| ¿Son comparables los turnos? | Media similar, mediana y dispersión distintas | Investigar diferencias de composición, asistencia y evaluación antes de atribuir causas. |
| ¿Qué tan exigente fue la evaluación? | El P75 es 96,26% | Revisar rúbricas y evidencia de aprendizaje junto con resultados de otras ediciones. |

Estas son líneas de investigación, no recomendaciones de cambiar calificaciones ni conclusiones sobre docentes o estudiantes.

## Reproducibilidad

**No necesitás el PDF original.** Incluyo los datos agrupados y estadísticos de origen que permiten reproducir todos los gráficos y los cálculos derivados, sin nombres, identificadores ni notas de alumnos.

[Datos agrupados](data/distribucion.csv) · [Momentos estadísticos](data/momentos.csv) · [Cuantiles](data/cuantiles.csv) · [Umbrales](data/umbrales.csv) · [Fuente y límites](data/FUENTES.md) · [Resultados calculados](resultados.json) · [Informe estadístico complementario](INFORME.md)

Con Python 3.12, desde la carpeta del proyecto:

```bash
python analizar.py
python generar_visuales.py
python -m unittest -v
python analizar.py --check
python generar_visuales.py --check
```

Los gráficos se generan en SVG sin dependencias externas. Los archivos de entrada no son notas sintéticas. Las medias y desviaciones se recalculan desde los momentos agregados; los cuantiles son estadísticas precomputadas en origen. Para auditar de forma independiente la transcripción de las notas originales se necesitaría autorización de UTEC.

## Alcance

Estudio descriptivo de una edición y de los alumnos que figuran en el listado. No mide retención, aprendizaje causal, calidad docente ni diferencia atribuible al turno. Los porcentajes se calculan sobre el grupo indicado; se usan redondeos solo al presentar. El PDF original no se publica.

**Federico Ramos** · Analista de datos junior · [GitHub](https://github.com/federicoramos67) · Análisis reproducible con Python y apoyo de IA.
