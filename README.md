# Análisis de resultados de alumnos | UTEC – Las Piedras

Análisis estadístico reproducible de los resultados finales del **Certificado en Desarrollo de Soluciones Digitales con IA**, UTEC (18 de diciembre de 2026).

Proyecto de portafolio de Federico Ramos. El objetivo es convertir una tabla académica en evidencia estadística verificable, sin divulgar información personal de terceros.

## Resultados principales

| Indicador | Resultado |
|---|---:|
| Estudiantes analizados | 81 |
| Aprobación observada | 100% |
| Media | 90.50% |
| Mediana | 92.93% |
| Nota del autor | 91.18% |
| Posición descendente | 46 de 81 |
| Nota ≥ 95% | 30 de 81 |

La nota del autor supera la media, pero la concentración de valores altos explica que su posición quede cerca de la mitad de la distribución. El proyecto no atribuye diferencias observadas a los turnos de forma causal.

![Distribución relativa de notas](reports/distribution.svg)

## Reproducibilidad

Requiere Python 3.12+. Los cálculos usan la biblioteca estándar; pypdf se instala únicamente si se procesa directamente el PDF.

    python -m pip install -r requirements-pdf.txt
    python -m src.benchmark "data/resultados.pdf" --expected-n 81
    python -m unittest discover -s tests -v

El PDF debe obtenerse de una fuente autorizada y guardarse en data/ (ignorado por Git). También se admite un TXT extraído localmente o un CSV privado normalizado.

## Entregables

- [Informe estadístico](reports/report.md)
- [Indicadores completos (JSON)](reports/summary.json)
- [Estadísticas por turno (CSV)](reports/statistics.csv)
- [Distribución relativa (CSV)](reports/distribution.csv)
- [Metodología y limitaciones](docs/methodology.md)

El PDF original, los datos individuales y los identificadores personales no forman parte del repositorio.

