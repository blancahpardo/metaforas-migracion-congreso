"""Paso 7. Categoría de control (acogida, travesía, trayecto): muestra ciega, revisión y resultados.

Códigos:
  H = hospitalidad asumida por el orador (acoger a personas migrantes o refugiadas, «país de acogida»)
  R = hospitalidad atribuida a otros sin adhesión o rechazada («no podemos permitirnos acoger…»)
  I = uso institucional o técnico («centro/sistema/plazas de acogida», acogida de menores tutelados)
  V = viaje de las personas migrantes («travesía», «trayecto»)
  L = no pertinente («acogerse a una ley», nombres de entidades, referente no migratorio)

Uso:
  python3 07_control.py muestra   -> control_muestra_ciega.xlsx (20 %, estratificada por código de la 1.ª pasada)
  python3 07_control.py kappa     -> kappa entre la 1.ª pasada y la muestra ciega
  python3 07_control.py revision  -> control_revision.xlsx (todos los casos, con la 1.ª pasada a la vista)
  python3 07_control.py resultados-> aplica la revisión (si existe) y escribe resultados_control.txt
"""
import csv
import gzip
import os
import random
import re
import sys
from collections import Counter, defaultdict

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "datos")
PRIMERA = os.path.join(D, "codigos_control_primera_pasada.txt")
DEFINITIVO = os.path.join(D, "codigos_control.txt")
MUESTRA = os.path.join(BASE, "control_muestra_ciega.xlsx")
REVISION = os.path.join(BASE, "control_revision.xlsx")
CODIGOS = "HRIVL"
csv.field_size_limit(10**9)

CRIT = [
    ("QUÉ ES CADA CÓDIGO", ""),
    ("H = HOSPITALIDAD ASUMIDA", "El orador presenta la llegada de personas migrantes o refugiadas como un acto de acogida que asume o reclama: «España es un país de acogida»; «hay que acoger a los refugiados»; «cumplir los compromisos de acogida»."),
    ("R = HOSPITALIDAD ATRIBUIDA O RECHAZADA", "El orador atribuye la acogida a otros sin hacerla suya, la cita con distancia o la rechaza: «ustedes utilizan razones humanitarias para acoger a África»; «no podemos permitirnos acoger a siete millones»; «la consigna ‘acogida de refugiados’ es una hipocresía»."),
    ("I = INSTITUCIONAL", "Nombre de un dispositivo, sistema o procedimiento: «centro de acogida», «Sistema Nacional de Acogida», «plazas de acogida», «primera acogida», acogida de menores tutelados."),
    ("V = VIAJE", "«Travesía» o «trayecto» de las personas migrantes."),
    ("L = NO PERTINENTE", "«Acogerse a» una ley o un procedimiento; nombres de entidades (Red Acoge, Valencia Acoge); referente no migratorio («la acogida del líder del Frente Polisario»; «acoger esta realidad»)."),
    ("", ""),
    ("CÓMO DECIDIR", "Lee la frase entera. Si hay duda entre H y R, decide por lo que defiende el orador a continuación y anótalo en la Nota."),
    ("", ""),
    ("FRONTERA H / I (fijada tras la muestra ciega)", "Criterio de la codificación ciega: I cuando la palabra nombra un procedimiento, un sistema, unos requisitos, unas plazas, unas infraestructuras o una función administrativa, aunque el orador lo presente como solidario o lo critique («procedimientos de asilo y acogida», «procesos de acogida», «sistema de asilo y acogida», «plazas para acoger», «requisitos de acogida»). H cuando el orador asume o reclama la acogida como orientación política o compromiso propio («políticas de acogida» frente a internamiento, «reforzaremos nuestra capacidad de acogida», «mala política de acogida» de la UE criticada sin rechazar acoger). R también cuando niega que exista una voluntad de acogida o cuando el fragmento atribuye la acogida a otros sin adhesión. L cuando el objeto de «acoger» no son personas migrantes o refugiadas (p. ej., «la civilización que lo acoge», referido al islam)."),
    ("COLUMNA «ATENCIÓN H/I»", "«sí» = la ocurrencia tiene léxico administrativo cerca (sistema, plazas, procedimiento, políticas, recursos, cifras…). En la muestra ciega, los 13 desacuerdos H/I estuvieron todos en casos así y ninguno fuera de ellos: revísalos uno a uno con el criterio anterior."),
]
BORDE = Border(*(Side(style="thin", color="D9D9D9"),) * 4)


def candidatos():
    return {x["cand_id"]: x for x in csv.DictReader(open(os.path.join(D, "candidatos.tsv"), encoding="utf-8"), delimiter="\t")
            if x["dominio"] == "control"}


LEX_HI = re.compile(r"sistema|procedimiento|proceso|plaza|centro|infraestructura|recurso|capacidad|fondo|requisito|programa|"
                    r"dispositivo|competencia|tramit|administraci|política|personal|financ|presupuest|coordinaci|\d", re.I)


def atencion(x, cod):
    """Casos H o I con léxico administrativo a ±8 palabras: frontera H/I que la muestra ciega mostró inestable."""
    if cod not in "HI":
        return ""
    t = x["contexto"]
    i = t.find("[[")
    ventana = " ".join(t[:i].split()[-8:] + t[i:].split()[:8])
    return "sí" if LEX_HI.search(ventana) else ""


def leer(p):
    return dict(l.split() for l in open(p, encoding="utf-8"))


def hoja_criterios(wb):
    ws = wb.create_sheet("LEER PRIMERO", 0)
    for a, b in CRIT:
        ws.append([a, b])
    for r in ws.iter_rows():
        r[0].font = Font(bold=True)
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 110


def formato(ws, n, col_amarilla, anchos):
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="13283D")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for r in range(2, n + 2):
        for c in ws[r]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDE
        ws.cell(r, col_amarilla).fill = PatternFill("solid", fgColor="FFF2CC")
    for i, w in enumerate(anchos):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    dv = DataValidation(type="list", formula1='"' + ",".join(CODIGOS) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    col = chr(64 + col_amarilla)
    dv.add(f"{col}2:{col}{n + 1}")


def muestra():
    if os.path.exists(MUESTRA):
        sys.exit("La muestra ya existe; no se regenera.")
    cand, prim = candidatos(), leer(PRIMERA)
    rnd = random.Random(2027)
    grupos = defaultdict(list)
    for cid in sorted(prim):
        grupos[prim[cid]].append(cid)
    sel = []
    for k, ids in sorted(grupos.items()):
        sel += rnd.sample(ids, max(1, round(len(ids) * 0.20)))
    rnd.shuffle(sel)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Muestra_ciega"
    ws.append(["Nº interno", "Año", "Forma", "Contexto (la palabra va entre [[ ]])", "TU CÓDIGO (H/R/I/V/L)", "Nota (opcional)"])
    for cid in sel:
        x = cand[cid]
        ws.append([cid, x["anio"], x["forma"], x["contexto"], "", ""])
    formato(ws, len(sel), 5, [10, 7, 12, 100, 14, 30])
    hoja_criterios(wb)
    wb.save(MUESTRA)
    print(f"{len(sel)} casos -> {MUESTRA}")


def kappa():
    prim = leer(PRIMERA)
    ws = openpyxl.load_workbook(MUESTRA)["Muestra_ciega"]
    pares = [(prim[f[0]], (f[4] or "").strip().upper()) for f in ws.iter_rows(min_row=2, values_only=True)
             if (f[4] or "").strip().upper() and (f[4] or "").strip().upper() in CODIGOS]
    n = len(pares)
    if not n:
        sys.exit("La muestra ciega está vacía.")
    po = sum(a == b for a, b in pares) / n
    c1, c2 = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(c1[k] * c2[k] for k in CODIGOS) / n ** 2
    k = (po - pe) / (1 - pe) if pe < 1 else 1.0
    print(f"n = {n}; acuerdo observado = {po:.3f}; kappa de Cohen = {k:.3f}")
    print("Desacuerdos:", [(a, b) for a, b in pares if a != b])


def revision():
    if os.path.exists(REVISION):
        sys.exit("La revisión ya existe; no se regenera.")
    cand, prim = candidatos(), leer(PRIMERA)
    ciego = {}
    if os.path.exists(MUESTRA):
        ciego = {f[0]: ((f[4] or "").strip().upper(), f[5] or "") for f in
                 openpyxl.load_workbook(MUESTRA)["Muestra_ciega"].iter_rows(min_row=2, values_only=True)}
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Revision"
    ws.append(["Nº interno", "Año", "Forma", "Contexto (la palabra va entre [[ ]])", "Código de la 1.ª pasada",
               "TU CÓDIGO si no estás de acuerdo", "Nota", "Tu código ciego", "Tu nota ciega", "Atención H/I"])
    for cid in sorted(prim):
        x = cand[cid]
        c, nta = ciego.get(cid, ("", ""))
        ws.append([cid, x["anio"], x["forma"], x["contexto"], prim[cid], "", "", c, nta, atencion(x, prim[cid])])
    n = len(prim)
    formato(ws, n, 6, [10, 7, 12, 90, 11, 14, 28, 10, 28, 10])
    for r in range(2, n + 2):
        if ws.cell(r, 8).value and ws.cell(r, 8).value != ws.cell(r, 5).value:
            for c in range(1, 11):
                if c != 6:
                    ws.cell(r, c).fill = PatternFill("solid", fgColor="F8CBAD")
        elif ws.cell(r, 10).value:
            ws.cell(r, 10).fill = PatternFill("solid", fgColor="DDEBF7")
    ws.auto_filter.ref = f"A1:J{n + 1}"
    hoja_criterios(wb)
    wb.save(REVISION)
    print(f"{n} casos -> {REVISION}")


def resultados():
    cand, prim = candidatos(), leer(PRIMERA)
    cod = dict(prim)
    cambios = 0
    if os.path.exists(REVISION):
        for f in openpyxl.load_workbook(REVISION)["Revision"].iter_rows(min_row=2, values_only=True):
            nuevo = (f[5] or "").strip().upper()
            if nuevo and nuevo in CODIGOS and nuevo != cod[f[0]]:
                cod[f[0]] = nuevo
                cambios += 1
    with open(DEFINITIVO, "w", encoding="utf-8") as fh:
        for cid in prim:
            fh.write(f"{cid} {cod[cid]}\n")
    sub = list(csv.DictReader(gzip.open(os.path.join(D, "subcorpus_M.tsv.gz"), "rt", encoding="utf-8"), delimiter="\t"))

    def pal(f):
        return sum(int(s["palabras"]) for s in sub if f(s))

    def tasa(n, w):
        return f"{1e5 * n / w:5.1f}" if w else "  —  "

    out = [f"Categoría de control · {len(cod)} candidatos · cambios de revisión aplicados: {cambios}",
           f"Códigos: {dict(Counter(cod.values()))}", ""]
    H = [cand[c] for c, v in cod.items() if v == "H"]
    Rr = [cand[c] for c, v in cod.items() if v == "R"]
    anios = sorted({x["anio"] for x in cand.values()})
    out.append("Por año (tasa por 100 000 palabras):   H (asumida)   R (atribuida/rechazada)")
    for a in anios:
        w = pal(lambda s: s["anio"] == a)
        nh, nr = sum(x["anio"] == a for x in H), sum(x["anio"] == a for x in Rr)
        out.append(f"  {a}: H={nh:3d} ({tasa(nh, w)})   R={nr:3d} ({tasa(nr, w)})")
    out.append("")
    for lab, ys in (("2015-2019", ("2015", "2016", "2017", "2018", "2019")), ("2020-2023", ("2020", "2021", "2022", "2023"))):
        w = pal(lambda s: s["anio"] in ys)
        nh, nr = sum(x["anio"] in ys for x in H), sum(x["anio"] in ys for x in Rr)
        out.append(f"  {lab}: H={nh} ({tasa(nh, w)})  R={nr} ({tasa(nr, w)})")
    for k in ("si", "no"):
        w = pal(lambda s: s["canarias"] == k)
        nh, nr = sum(x["canarias"] == k for x in H), sum(x["canarias"] == k for x in Rr)
        out.append(f"  Canarias={k}: H={nh} ({tasa(nh, w)})  R={nr} ({tasa(nr, w)})")
    txt = "\n".join(out)
    open(os.path.join(BASE, "resultados_control.txt"), "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    {"muestra": muestra, "kappa": kappa, "revision": revision, "resultados": resultados}[sys.argv[1]]()
