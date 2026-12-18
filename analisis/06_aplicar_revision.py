"""Paso 6. Aplica la revisión de la autora (revision_codificacion.xlsx) y recalcula.

La columna G («TU CÓDIGO si no estás de acuerdo») solo se rellena cuando la autora
cambia el código de la primera pasada. El script:
  1. parte de datos/codigos_primera_pasada.txt (copia intacta de la primera pasada);
  2. aplica los cambios y escribe datos/codigos_manual.txt (codificación definitiva);
  3. guarda la lista de cambios en datos/cambios_revision.tsv;
  4. vuelve a ejecutar 03_resultados.py.
"""
import os
import subprocess
import sys

import openpyxl

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "datos")

primera = dict(l.split() for l in open(os.path.join(D, "codigos_primera_pasada.txt"), encoding="utf-8"))
ws = openpyxl.load_workbook(os.path.join(BASE, "revision_codificacion.xlsx"))["Revision"]
cambios = []
for fila in ws.iter_rows(min_row=2, values_only=True):
    cid, nuevo, nota = fila[0], (fila[6] or "").strip().upper(), fila[7] or ""
    if not nuevo:
        continue
    if nuevo not in {"U", "M", "L"}:
        sys.exit(f"Código no válido en {cid}: {nuevo!r} (solo U, M o L)")
    if nuevo != primera[cid]:
        cambios.append((cid, primera[cid], nuevo, nota))
definitivo = dict(primera)
for cid, _, nuevo, _ in cambios:
    definitivo[cid] = nuevo
with open(os.path.join(D, "codigos_manual.txt"), "w", encoding="utf-8") as fh:
    for cid in primera:
        fh.write(f"{cid} {definitivo[cid]}\n")
with open(os.path.join(D, "cambios_revision.tsv"), "w", encoding="utf-8") as fh:
    fh.write("cand_id\tprimera_pasada\trevision\tnota\n")
    for c in cambios:
        fh.write("\t".join(map(str, c)) + "\n")
print(f"{len(cambios)} códigos cambiados de {len(primera)}.")
subprocess.run([sys.executable, os.path.join(BASE, "03_resultados.py")], check=True, stdout=subprocess.DEVNULL)
print("Resultados recalculados en resultados.txt (los de la primera pasada siguen en resultados_primera_pasada.txt).")
