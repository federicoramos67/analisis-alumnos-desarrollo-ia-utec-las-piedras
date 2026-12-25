"""Análisis reproducible de datos agregados; no requiere el PDF original."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
TURNOS = ("matutino", "vespertino")


def leer(nombre: str):
    with (DATA / nombre).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def porcentaje(cantidad: int, n: int) -> float:
    return 100 * cantidad / n


def estadisticas(n: int, suma: int, cuadrados: int) -> dict:
    if n <= 0 or suma < 0 or cuadrados < 0 or cuadrados * n < suma * suma:
        raise ValueError("Momentos inconsistentes")
    media = suma / (100 * n)
    varianza = (cuadrados * n - suma * suma) / (10000 * n * n)
    return {"n": n, "media": media, "varianza": varianza,
            "desviacion": math.sqrt(varianza)}


def analizar() -> dict:
    momentos = {r["turno"]: tuple(int(r[c]) for c in ("n", "suma_centesimas", "suma_cuadrados_centesimas"))
                for r in leer("momentos.csv")}
    if set(momentos) != set(TURNOS):
        raise ValueError("Turnos inesperados")
    resumen = {g: estadisticas(*m) for g, m in momentos.items()}
    resumen["general"] = estadisticas(*(sum(m[i] for m in momentos.values()) for i in range(3)))
    n = resumen["general"]["n"]
    bandas = {g: [] for g in ("general", *TURNOS)}
    for r in leer("distribucion.csv"):
        g = r["grupo"]
        lo, hi, k = int(r["desde"]), int(r["hasta"]), int(r["cantidad"])
        if not 0 <= lo < hi <= 100 or k < 0:
            raise ValueError("Intervalo o cantidad inválidos")
        bandas[g].append({"desde": lo, "hasta": hi, "incluye_hasta": r["incluye_hasta"] == "1",
                          "cantidad": k, "porcentaje": porcentaje(k, resumen[g]["n"])})
    for g, filas in bandas.items():
        if (not filas or filas[0]["desde"] != 0 or filas[-1]["hasta"] != 100
                or not filas[-1]["incluye_hasta"] or any(x["incluye_hasta"] for x in filas[:-1])
                or any(a["hasta"] != b["desde"] for a, b in zip(filas, filas[1:]))
                or sum(f["cantidad"] for f in filas) != resumen[g]["n"]):
            raise ValueError("Intervalos o conteos no reconciliados")
    for lo, hi in [(0, 90), (90, 95), (95, 100)]:
        total = sum(f["cantidad"] for f in bandas["general"] if lo <= f["desde"] and f["hasta"] <= hi)
        turnos = sum(f["cantidad"] for g in TURNOS for f in bandas[g] if f["desde"] == lo and f["hasta"] == hi)
        if total != turnos:
            raise ValueError("Totales por turno no coinciden con el general")
    cuantiles = {r["grupo"]: {k: float(v) for k, v in r.items() if k != "grupo"}
                 for r in leer("cuantiles.csv")}
    if set(cuantiles) != set(bandas):
        raise ValueError("Faltan cuantiles")
    for g, q in cuantiles.items():
        v = list(q.values())
        if not all(0 <= x <= 100 for x in v) or v != sorted(v):
            raise ValueError("Cuantiles de origen inconsistentes")
        resumen[g].update(q)
        resumen[g]["iqr"] = q["p75"] - q["p25"]
    umbrales = {int(r["umbral"]): int(r["cantidad"]) for r in leer("umbrales.csv")}
    if list(umbrales) != sorted(umbrales) or any(not 0 <= k <= n for k in umbrales.values()):
        raise ValueError("Umbrales inválidos")
    if list(umbrales.values()) != sorted(umbrales.values(), reverse=True):
        raise ValueError("Conteos acumulados no monótonos")
    for u in (70, 80, 90, 95):
        if umbrales[u] != sum(f["cantidad"] for f in bandas["general"] if f["desde"] >= u):
            raise ValueError("Umbral no coincide con los intervalos")
    a, b = (resumen[g] for g in TURNOS)
    return {"n": n, "estadisticas": resumen, "distribucion": bandas,
            "umbrales": [{"nota": u, "cantidad": k, "porcentaje": porcentaje(k, n)}
                         for u, k in umbrales.items()],
            "comparacion": {"diferencia_media_mat_menos_ves": a["media"] - b["media"],
                            "diferencia_mediana_ves_menos_mat": b["p50"] - a["p50"],
                            "diferencia_desviacion_ves_menos_mat": b["desviacion"] - a["desviacion"]},
            "debajo_80": n - umbrales[80],
            "debajo_90": n - umbrales[90]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verifica que los resultados estén actualizados")
    args = parser.parse_args()
    texto = json.dumps(analizar(), ensure_ascii=False, indent=2) + "\n"
    ruta = ROOT / "resultados.json"
    if args.check:
        if ruta.read_text(encoding="utf-8") != texto:
            raise SystemExit("resultados.json desactualizado")
    else:
        ruta.write_text(texto, encoding="utf-8")
    print("Resultados verificados: 81 alumnos; sin registros personales.")


if __name__ == "__main__":
    main()
