"""Paso 4. Doble codificación ciega de una submuestra y cálculo de kappa de Cohen.

Uso:
  python3 04_doble_codificacion.py muestra   -> crea doble_codificacion_muestra.xlsx (20 %, estratificada por dominio)
  python3 04_doble_codificacion.py kappa     -> lee la columna «codigo_2» ya rellenada y calcula kappa

La muestra no muestra los códigos de la primera codificación.
"""
import csv
import os
import random
import sys
from collections import Counter, defaultdict

import openpyxl
from openpyxl.styles import Alignment, Font

BASE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(BASE, "doble_codificacion_muestra.xlsx")
PROPORCION = 0.20
SEMILLA = 2027


def cargar():
    return list(csv.DictReader(open(os.path.join(BASE, "datos", "candidatos_codificados.tsv"), encoding="utf-8"),
                               delimiter="\t"))


def muestra():
    if os.path.exists(XLSX):
        sys.exit("La muestra ya existe; no se regenera para no borrar la codificación.")
    cand = cargar()
    rnd = random.Random(SEMILLA)
    por_dom = defaultdict(list)
    for x in cand:
        por_dom[x["dominio"]].append(x)
    sel = []
    for d, xs in sorted(por_dom.items()):
        k = max(1, round(len(xs) * PROPORCION))
        sel += rnd.sample(xs, k)
    rnd.shuffle(sel)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Muestra"
    ws.append(["cand_id", "anio", "dominio", "lema", "forma", "contexto", "codigo_2", "nota"])
    for x in sel:
        ws.append([x["cand_id"], x["anio"], x["dominio"], x["lema"], x["forma"], x["contexto"], "", ""])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.column_dimensions["F"].width = 120
    for row in ws.iter_rows(min_row=2):
        row[5].alignment = Alignment(wrap_text=True, vertical="top")
    ins = wb.create_sheet("Instrucciones")
    for linea in [
        "Escriba en «codigo_2» una sola letra por fila, sin consultar la primera codificación:",
        "U = uso metafórico asumido por el orador con referente migratorio (personas migrantes o el fenómeno).",
        "M = mención: el orador cita, atribuye a otro grupo, niega o rechaza la expresión o el marco.",
        "L = no pertinente: sentido literal (p. ej., aglomeración física, ataque a agentes) o referente no migratorio.",
        "Criterios fijados en la primera codificación:",
        "- «flujo(s) migratorio(s)», «presión migratoria», «cuota/cupo/reparto de refugiados» cuentan como U (metáfora convencional).",
        "- La cita de otro avalada por el orador (p. ej., titulares de prensa usados como prueba) cuenta como U.",
        "- La denuncia de un trato («hacinados como ganado», «tratados como mercancías») cuenta como M.",
        "- La saturación física de un centro concreto cuenta como L; el colapso de un sistema por las llegadas, como U.",
        "- «Presión» diplomática (instrumento de presión de un Estado) cuenta como L.",
        "La palabra detectada va entre dobles corchetes [[ ]] en la columna «contexto».",
    ]:
        ins.append([linea])
    ins.column_dimensions["A"].width = 140
    wb.save(XLSX)
    print(f"{len(sel)} candidatos -> {XLSX}")


def kappa():
    # Siempre contra la primera pasada intacta, aunque ya se haya aplicado la revisión.
    primera = dict(l.split() for l in open(os.path.join(BASE, "datos", "codigos_primera_pasada.txt"), encoding="utf-8"))
    wb = openpyxl.load_workbook(XLSX)
    ws = wb["Muestra_ciega"] if "Muestra_ciega" in wb.sheetnames else wb.active
    pares = []
    for fila in ws.iter_rows(min_row=2, values_only=True):
        cid, c2 = fila[0], (fila[6] or "").strip().upper()
        if c2 in {"U", "M", "L"}:
            pares.append((primera[cid], c2))
    n = len(pares)
    if not n:
        sys.exit("No hay códigos en la columna «TU CÓDIGO (U/M/L)» de la hoja Muestra_ciega.")
    po = sum(a == b for a, b in pares) / n
    c1 = Counter(a for a, _ in pares)
    c2 = Counter(b for _, b in pares)
    pe = sum(c1[k] * c2[k] for k in "UML") / n ** 2
    k = (po - pe) / (1 - pe) if pe < 1 else 1.0
    print(f"n = {n}; acuerdo observado = {po:.3f}; kappa de Cohen = {k:.3f}")
    print("Desacuerdos:", [(a, b) for a, b in pares if a != b])


if __name__ == "__main__":
    {"muestra": muestra, "kappa": kappa}[sys.argv[1] if len(sys.argv) > 1 else "muestra"]()
