"""Genera cuatro gráficos SVG con el estilo editorial de los proyectos del autor."""
from __future__ import annotations
import argparse
from html import escape
from pathlib import Path
from analizar import analizar, ROOT

BG="#101827"
PANEL="#18263a"
WHITE="#f5f7fa"
MUTED="#b8c5d6"
BLUE="#77b8ff"
GOLD="#f5b86b"
GRID="#34455b"
SOFT="#5379a2"
LIGHT="#dde4ed"
W,H=1400,800
OUT=ROOT/"assets"


def pct(x, dec=1):
    return f"{x:.{dec}f}%".replace(".", ",")


def num(x, dec=2):
    return f"{x:.{dec}f}".replace(".", ",")


class Grafico:
    def __init__(self, titulo, subtitulo, index):
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(titulo, quote=True)}">',
                    f'<title>{escape(titulo)}</title>',
                    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
                    f'<rect width="12" height="{H}" fill="{BLUE}"/>',
                    '<g font-family="Segoe UI, Arial, sans-serif">']
        self.text(55,52,f"UTEC EN DATOS  /  RESULTADOS ACADÉMICOS",19,BLUE,True)
        self.text(1345,52,f"LAS PIEDRAS  /  {index:02d}",19,MUTED,True,"end")
        self.text(55,115,titulo,42,WHITE,True)
        self.text(55,160,subtitulo,24,MUTED)
        self.rect(55,198,1290,454,PANEL,22)

    def text(self,x,y,v,s=25,c=WHITE,b=False,anchor="start"):
        self.parts.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{anchor}">{escape(str(v))}</text>')

    def rect(self,x,y,w,h,c,r=0):
        self.parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{c}"/>')

    def line(self,x1,y1,x2,y2,c=GRID,w=2):
        self.parts.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')

    def circle(self,x,y,r,c):
        self.parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>')

    def diamond(self,x,y,r,c):
        self.parts.append(f'<polygon points="{x},{y-r} {x+r},{y} {x},{y+r} {x-r},{y}" fill="{c}"/>')

    def footer(self,insight,nota="Fuente: resultados finales UTEC · 18/12/2026 · Certificado en Desarrollo de Soluciones Digitales con IA."):
        self.text(55,704,insight,25,WHITE,True)
        self.text(55,752,nota,19,MUTED)

    def svg(self):
        return "\n".join(self.parts+["</g></svg>"])+"\n"


def distribucion(r):
    g=Grafico("¿Cómo se distribuyeron las notas?",
              "81 estudiantes · evaluación final con proyecto incluido · porcentaje del total",1)
    filas=r["distribucion"]["general"][1:]
    g.text(90,240,"RANGO DE CALIFICACIÓN",17,MUTED,True)
    g.text(1305,240,"ALUMNOS  /  PARTICIPACIÓN",17,MUTED,True,"end")
    for i,f in enumerate(filas):
        y=285+i*83
        etiqueta=f"{f['desde']}–{f['hasta']}%" if f["incluye_hasta"] else f"{f['desde']} a menos de {f['hasta']}%"
        g.text(90,y,etiqueta,25,WHITE,True)
        g.text(1305,y,f"{f['cantidad']}  ·  {pct(f['porcentaje'])}",25,BLUE if i==3 else WHITE,True,"end")
        g.rect(90,y+14,1215,22,GRID,7)
        g.rect(90,y+14,1215*f["porcentaje"]/100,22,BLUE if i==3 else SOFT,7)
    g.text(90,628,"Por debajo de 70%: 0 alumnos",23,MUTED)
    g.footer(f"49 de 81 alumnos (60,5%) alcanzaron al menos 90%; 7 obtuvieron menos de 80%.")
    return g.svg()


def turnos(r):
    g=Grafico("¿Se parecen los resultados de ambos turnos?",
              "Frecuencias relativas por turno · grupos de distinto tamaño comparados sobre la misma escala",2)
    colores={"matutino":BLUE,"vespertino":GOLD}
    for i,turno in enumerate(("matutino","vespertino")):
        x=925+205*i
        g.rect(x,224,15,15,colores[turno],3)
        g.text(x+24,239,f"{turno.capitalize()} (n={r['estadisticas'][turno]['n']})",18,MUTED,True)
    x0,ancho=315,885
    for valor in range(0,101,20):
        x=x0+ancho*valor/100
        g.line(x,269,x,596,GRID,1)
        g.text(x,625,f"{valor}%",18,MUTED,False,"middle")
    etiquetas=["Menos de 90%","90 a menos de 95%","95 a 100%"]
    for i,etiqueta in enumerate(etiquetas):
        y=286+i*105
        g.text(90,y+34,etiqueta,23,WHITE,True)
        for j,turno in enumerate(("matutino","vespertino")):
            f=r["distribucion"][turno][i]
            by=y+j*34
            w=ancho*f["porcentaje"]/100
            g.rect(x0,by,w,24,colores[turno],7)
            g.text(x0+w+12,by+20,f"{pct(f['porcentaje'])}  ({f['cantidad']})",22,WHITE,True)
    g.footer("El vespertino concentra más alumnos en 90–95%; el matutino, por debajo de 90%.",
             "Fuente: resultados finales UTEC · porcentaje calculado dentro de cada turno. Las barras no miden causalidad.")
    return g.svg()


def dispersion(r):
    g=Grafico("¿Una media similar implica notas similares?",
              "Comparación de la distribución: mínimo, cuartiles, mediana, máximo y media",3)
    x0,ancho=235,1045
    def xp(v): return x0+ancho*(v-70)/30
    for v in (70,75,80,85,90,95,100):
        x=xp(v)
        g.line(x,284,x,568,GRID,1)
        g.text(x,597,f"{v}%",19,MUTED,False,"middle")
    g.rect(90,223,26,16,SOFT,3)
    g.text(128,238,"P25–P75 (50% central)",19,MUTED)
    g.line(440,232,480,232,WHITE,4)
    g.text(495,238,"mín.–máx.",19,MUTED)
    g.line(700,221,700,241,WHITE,4)
    g.text(715,238,"mediana",19,MUTED)
    g.diamond(940,231,7,GOLD)
    g.text(958,238,"media",19,MUTED)
    for i,turno in enumerate(("matutino","vespertino")):
        s=r["estadisticas"][turno]
        y=365+145*i
        color=BLUE if i==0 else GOLD
        g.text(90,y-6,turno.capitalize(),23,WHITE,True)
        g.text(90,y+25,f"DE {num(s['desviacion'])} p.p.",17,MUTED)
        g.line(xp(s["minimo"]),y,xp(s["maximo"]),y,LIGHT,4)
        g.line(xp(s["minimo"]),y-12,xp(s["minimo"]),y+12,LIGHT,3)
        g.line(xp(s["maximo"]),y-12,xp(s["maximo"]),y+12,LIGHT,3)
        g.rect(xp(s["p25"]),y-26,xp(s["p75"])-xp(s["p25"]),52,SOFT if i==0 else "#82653d",6)
        g.line(xp(s["p50"]),y-26,xp(s["p50"]),y+26,WHITE,5)
        g.diamond(xp(s["media"]),y,10,GOLD if i==0 else BLUE)
        g.text(xp(s["p50"]),y-38,f"Mediana {pct(s['p50'],2)}",20,WHITE,True,"middle")
        g.text(xp(s["media"]),y+56,f"Media {pct(s['media'],2)}",20,color,True,"middle")
    g.footer("Solo 0,03 p.p. separan las medias; 2,12 p.p. separan las medianas.",
             "Fuente: resultados finales UTEC · DE poblacional; cuartiles calculados en origen. No demuestra un efecto del horario.")
    return g.svg()


def umbrales(r):
    g=Grafico("¿Qué significa alcanzar una nota alta?",
              "Cantidad y proporción de alumnos que alcanzaron distintos umbrales de calificación",4)
    filas=[f for f in r["umbrales"] if f["nota"]>=90]
    for i,f in enumerate(filas):
        y=278+i*100
        g.text(90,y,f"{f['nota']}% o más",30,WHITE,True)
        g.text(910,y,f"{f['cantidad']} de {r['n']}  ·  {pct(f['porcentaje'])}",28,BLUE,True,"end")
        g.rect(90,y+18,820,25,GRID,8)
        g.rect(90,y+18,820*f["porcentaje"]/100,25,BLUE if i==0 else SOFT,8)
    g.rect(992,234,315,374,BG,16)
    g.text(1018,278,"REFERENCIAS",20,MUTED,True)
    s=r["estadisticas"]["general"]
    for i,(etiqueta,v) in enumerate([("Mediana",s["p50"]),("Percentil 75",s["p75"]),("Percentil 90",s["p90"])]):
        y=322+i*83
        g.text(1018,y,etiqueta,19,MUTED)
        g.text(1018,y+36,pct(v,2),29,GOLD if i==1 else WHITE,True)
    g.text(90,624,"Umbrales acumulados: cada grupo incluye a quienes superan ese valor.",19,MUTED)
    g.footer("Un 95% es una nota muy alta, pero 30 alumnos llegaron a ese nivel.",
             "Fuente: resultados finales UTEC · percentiles de origen; no equivalen a ranking individual.")
    return g.svg()


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    r=analizar()
    items={"01-distribucion.svg":distribucion(r),"02-turnos.svg":turnos(r),
           "03-dispersion.svg":dispersion(r),"04-umbrales.svg":umbrales(r)}
    OUT.mkdir(exist_ok=True)
    for name,content in items.items():
        path=OUT/name
        if args.check:
            if path.read_text(encoding="utf-8")!=content:
                raise SystemExit(f"Gráfico desactualizado: {name}")
        else:
            path.write_text(content,encoding="utf-8")
    print(f"{len(items)} gráficos verificados.")


if __name__=="__main__":
    main()
