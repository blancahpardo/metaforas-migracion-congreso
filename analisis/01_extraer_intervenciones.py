"""Paso 1. Extrae todas las intervenciones de ParlaMint-ES 5.0 a una tabla TSV.

Fuente: ParlaMint-ES.tgz, ParlaMint 5.0, http://hdl.handle.net/11356/2004
(MD5 2ba1216f3fcf1300ee74f50efe42ec6a), descomprimido en ~/parlamint.

Salida: intervenciones.tsv.gz con una fila por intervención (<u>):
id, fecha, anio, legislatura, rol, tema_cap, palabras, texto

No se extraen el orador ni su afiliación: el análisis se ocupa del lenguaje de la Cámara
en su conjunto. Ambos datos pueden recuperarse de ParlaMint-ES a partir del identificador.
"""
import csv
import gzip
import os
import re
import sys
from glob import glob
from lxml import etree

RAIZ = os.path.expanduser("~/parlamint/ParlaMint-ES.TEI")
SALIDA = os.path.join(os.path.dirname(__file__), "datos", "intervenciones.tsv.gz")
TEI = "{http://www.tei-c.org/ns/1.0}"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"

def main():
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    ficheros = sorted(glob(os.path.join(RAIZ, "20*", "*.xml")))
    n = 0
    with gzip.open(SALIDA, "wt", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        w.writerow(["id", "fecha", "anio", "legislatura", "rol", "tema_cap", "palabras", "texto"])
        for f in ficheros:
            arbol = etree.parse(f)
            raiz = arbol.getroot()
            fecha = raiz.find(f".//{TEI}meeting[@ana='#parla.lower #parla.sitting']").get("n")
            leg = [m for m in raiz.iter(TEI + "meeting") if "#parla.term" in (m.get("ana") or "")]
            leg = leg[0].get("n") if leg else ""
            for u in raiz.iter(TEI + "u"):
                ana = (u.get("ana") or "").split()
                rol = next((a[1:] for a in ana if a.startswith("#")), "")
                tema = next((a[len("topic:"):] for a in ana if a.startswith("topic:")), "")
                texto = " ".join(" ".join("".join(s.itertext()).split()) for s in u.iter(TEI + "seg"))
                w.writerow([u.get(XMLID), fecha, fecha[:4], leg, rol, tema,
                            len(re.findall(r"\w+", texto)), texto])
                n += 1
    print(f"{len(ficheros)} sesiones, {n} intervenciones -> {SALIDA}", file=sys.stderr)


if __name__ == "__main__":
    main()
