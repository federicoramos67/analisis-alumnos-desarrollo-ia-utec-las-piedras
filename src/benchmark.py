"""Descriptive statistics for a certification cohort; publish aggregate results only."""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics as st
from dataclasses import dataclass
from pathlib import Path

SHIFTS = ("matutino", "vespertino")
BANDS = [(0, 70), (70, 80), (80, 90), (90, 95), (95, 100)]


@dataclass(frozen=True)
class Observation:
    score: float
    shift: str
    is_target: bool = False


def validate(rows: list[Observation], expected_n: int | None = None) -> None:
    if not rows:
        raise ValueError("Empty dataset")
    if expected_n is not None and len(rows) != expected_n:
        raise ValueError(f"Expected {expected_n} rows; found {len(rows)}")
    if any(not math.isfinite(r.score) or not 0 <= r.score <= 100 or
           r.shift not in SHIFTS for r in rows):
        raise ValueError("Invalid score or shift")
    if sum(r.is_target for r in rows) != 1:
        raise ValueError("Exactly one target is required")
    if any(not any(r.shift == shift for r in rows) for shift in SHIFTS):
        raise ValueError("Both shifts must be present")


def parse_text(text: str, target_name: str) -> list[Observation]:
    """Extract the source table; names/document numbers never enter the observations."""
    pattern = re.compile(
        r"^\s*(\d{1,3})\s+(.+?)\s+(?:\d{6,10}|\d+\s*/\s*[A-Za-z]?\d+)\s+"
        r"(\d+(?:[.,]\d+)?)%\s+(Aprobado|No\s+aprobado)\s+"
        r"Turno\s+(matutino|vespertino)\b", re.M | re.I
    )
    rows, numbers = [], []
    for m in pattern.finditer(text):
        number, name, score, status, shift = m.groups()
        numbers.append(int(number))
        value = float(score.replace(",", "."))
        if (status.casefold() == "aprobado") != (value >= 70):
            raise ValueError("Status inconsistent with score")
        rows.append(Observation(value, shift.lower(),
                                " ".join(name.split()).casefold() ==
                                " ".join(target_name.split()).casefold()))
    if sorted(numbers) != list(range(1, len(numbers) + 1)):
        raise ValueError("Missing or duplicate table row numbers")
    return rows


def load(path: Path, target_name: str) -> list[Observation]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            return [Observation(float(r["score"]), r["shift"], r["is_target"] == "1")
                    for r in csv.DictReader(f)]
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("Install the optional PDF requirement: pip install -r requirements-pdf.txt") from exc
        text = "\n".join(page.extract_text(extraction_mode="layout") or ""
                         for page in PdfReader(path).pages)
    elif suffix == ".txt":
        text = path.read_text(encoding="utf-8-sig")
    else:
        raise ValueError("Provide a PDF, extracted text, or private normalized CSV")
    return parse_text(text, target_name)


def quantile(values: list[float], q: float) -> float:
    """Linear interpolation on sorted values, equivalent to the common type-7 quantile."""
    if not values or not 0 <= q <= 1:
        raise ValueError("Invalid values or quantile")
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    low = math.floor(pos)
    high = math.ceil(pos)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def summarize(values: list[float]) -> dict:
    return {
        "n": len(values), "mean": st.mean(values), "median": st.median(values),
        "std_population": st.pstdev(values), "variance_population": st.pvariance(values),
        "min": min(values), "max": max(values),
        "iqr": quantile(values, .75) - quantile(values, .25),
        "percentiles": {str(x): quantile(values, x / 100) for x in (25, 50, 75, 90, 95)},
        "pass_rate_pct": 100 * sum(x >= 70 for x in values) / len(values),
        "count_95_plus": sum(x >= 95 for x in values),
        "count_97_plus": sum(x >= 97 for x in values),
    }


def histogram(values: list[float]) -> list[dict]:
    return [
        {"band": f"{lo}–{hi}" + (" (incl.)" if hi == 100 else ""),
         "count": sum(lo <= x < hi or (hi == 100 and x == 100) for x in values),
         "density_pct_per_point": 100 * sum(lo <= x < hi or (hi == 100 and x == 100) for x in values) / (len(values) * (hi - lo)),
         "share_pct": 100 * sum(lo <= x < hi or (hi == 100 and x == 100)
                                 for x in values) / len(values)}
        for lo, hi in BANDS
    ]


def analyze(rows: list[Observation], expected_n: int | None = None) -> dict:
    validate(rows, expected_n)
    values = [r.score for r in rows]
    target = next(r for r in rows if r.is_target)
    overall = summarize(values)
    greater = sum(x > target.score for x in values)
    groups = {shift: [r.score for r in rows if r.shift == shift] for shift in SHIFTS}
    return {
        "overall": overall,
        "shifts": {shift: summarize(group) for shift, group in groups.items()},
        "distribution": {"overall": histogram(values),
                         **{shift: histogram(group) for shift, group in groups.items()}},
        "benchmark": {
            "score": target.score, "shift": target.shift,
            "rank": greater + 1, "n": len(rows),
            "strictly_higher": greater, "ties_including_target": values.count(target.score),
            "percentile_rank_le_pct": 100 * sum(x <= target.score for x in values) / len(values),
            "z_score": ((target.score - overall["mean"]) / overall["std_population"]
                        if overall["std_population"] else None),
            "difference_from_mean_pp": target.score - overall["mean"],
            "difference_from_median_pp": target.score - overall["median"],
        },
    }


def format_number(v: float | None) -> str:
    return "N/A" if v is None else f"{v:.2f}"


def write_reports(result: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                     encoding="utf-8")
    groups = {"overall": result["overall"], **result["shifts"]}
    with (out / "statistics.csv").open("w", encoding="utf-8", newline="") as f:
        columns = ["group", "n", "mean", "median", "std_population", "variance_population",
                   "min", "max", "iqr", "pass_rate_pct", "count_95_plus", "count_97_plus"]
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for group, stats in groups.items():
            w.writerow({"group": group, **stats})
    with (out / "distribution.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["group", "band", "count", "share_pct", "density_pct_per_point"])
        for group, bands in result["distribution"].items():
            for band in bands:
                writer.writerow([group, band["band"], band["count"], round(band["share_pct"], 4), round(band["density_pct_per_point"], 6)])
    o, b = result["overall"], result["benchmark"]
    lines = [
        "# Análisis de resultados académicos | UTEC – Las Piedras", "",
        f"**N = {o['n']} | Aprobación: {o['pass_rate_pct']:.1f}% | Media: {o['mean']:.2f}%**",
        "", "## Resumen estadístico", "",
        "| Grupo | N | Media | Mediana | DE (p.p.) | Varianza (p.p.²) | Mín. | Máx. | IQR |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for group, v in groups.items():
        lines.append(f"| {group} | {v['n']} | {v['mean']:.2f}% | {v['median']:.2f}% | "
                     f"{v['std_population']:.2f} | {v['variance_population']:.2f} | "
                     f"{v['min']:.2f}% | {v['max']:.2f}% | {v['iqr']:.2f} |")
    lines += ["", "## Percentiles de la distribución", "",
              "| Percentil | Nota |", "|---:|---:|"]
    lines += [f"| P{k} | {v:.2f}% |" for k, v in o["percentiles"].items()]
    lines += ["", "## Distribución por turno", "",
              "![Distribución relativa por turno](distribution.svg)", "",
              "Las barras comparan el porcentaje de estudiantes dentro de cada grupo, "
              "no cantidades absolutas. Los intervalos tienen amplitudes diferentes; "
              "es una distribución de frecuencias relativas, no una densidad por unidad.", "",
              "## Posicionamiento personal (Federico Ramos)", "",
              f"- Nota: **{b['score']:.2f}%**.",
              f"- Ranking descendente: **{b['rank']}/{b['n']}** (ranking de competición).",
              f"- Percentil empírico (notas menores o iguales): **{b['percentile_rank_le_pct']:.2f}%**.",
              f"- Z-score: **{format_number(b['z_score'])}**.",
              f"- Diferencia frente a la media: **{b['difference_from_mean_pp']:+.2f} p.p.**.",
              f"- Diferencia frente a la mediana: **{b['difference_from_median_pp']:+.2f} p.p.**.",
              "", "## Concentración de resultados", "",
              f"{o['count_95_plus']} de {o['n']} estudiantes alcanzaron 95% o más; "
              f"{o['count_97_plus']} obtuvieron al menos 97%. "
              f"El máximo del grupo fue {o['max']:.2f}%. "
              "Una nota alta no se traduce necesariamente en un ranking alto cuando existe "
              "una fuerte concentración de resultados en el extremo superior.",
              "", "## Alcance y privacidad", "",
              "Fuente: resultados finales UTEC al 18/12/2026 (proyecto final incluido). "
              "Se describe este grupo, no se infiere superioridad causal entre turnos. "
              "DE y varianza poblacionales (ddof=0), percentiles interpolados tipo 7. "
              "No se publican identificadores ni registros individuales de terceros."]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    draw_chart(result, out / "distribution.svg")


def draw_chart(result: dict, path: Path) -> None:
    # Explicit labels and percentages; common baseline for both shifts.
    colors = {"matutino": "#2563eb", "vespertino": "#0e7490"}
    data = result["distribution"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="375" viewBox="0 0 880 375" role="img" aria-label="Distribución porcentual por turno">',
             '<rect width="880" height="375" fill="#fff"/>',
             '<g font-family="Arial,sans-serif" fill="#172033">',
             '<text x="32" y="34" font-size="23" font-weight="bold">Distribución de notas por turno</text>',
             '<text x="32" y="58" font-size="13">Porcentaje del turno en cada intervalo</text>']
    for i, shift in enumerate(SHIFTS):
        x = 515 + i * 155
        parts += [f'<rect x="{x}" y="44" width="12" height="12" fill="{colors[shift]}"/>',
                  f'<text x="{x+18}" y="55" font-size="13">{shift}</text>']
    start, span = 190, 600
    for tick in range(0, 101, 20):
        x = start + span * tick / 100
        parts += [f'<line x1="{x}" y1="82" x2="{x}" y2="324" stroke="#e2e8f0"/>',
                  f'<text x="{x}" y="348" text-anchor="middle" font-size="12">{tick}%</text>']
    for j, band in enumerate(data["matutino"]):
        y = 86 + j * 48
        label = band["band"]
        parts.append(f'<text x="32" y="{y+19}" font-size="14">{label}</text>')
        for i, shift in enumerate(SHIFTS):
            val = data[shift][j]["share_pct"]
            width = span * val / 100
            yy = y + i * 20
            parts.extend([f'<rect x="{start}" y="{yy}" width="{width:.2f}" height="15" fill="{colors[shift]}" rx="2"/>',
                          f'<text x="{start+width+5:.2f}" y="{yy+12}" font-size="11">{val:.1f}%</text>'])
    parts.append("</g></svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--target-name", default="Federico Ramos")
    parser.add_argument("--expected-n", type=int, default=81)
    parser.add_argument("--out", type=Path, default=Path("reports"))
    args = parser.parse_args()
    result = analyze(load(args.source, args.target_name), args.expected_n)
    write_reports(result, args.out)
    print(f"Verified {result['overall']['n']} records; aggregate reports in {args.out}")


if __name__ == "__main__":
    main()


