"""Paso 3. Cruza la codificación manual con los candidatos y calcula resultados.

Códigos manuales (datos/codigos_manual.txt), asignados leyendo cada contexto:
  U = uso metafórico asumido por el orador con referente migratorio
  M = mención: cita, atribución a otro grupo, negación o rechazo del marco
  L = no pertinente: sentido literal o referente no migratorio (falso positivo)

Se separan dos estratos de metáfora:
  convencional = flujo, presión, cuota, cupo, reparto (términos de gestión lexicalizados)
  marcada      = el resto (avalancha, oleada, invasión, asalto, ataque, manada...)
"""
import csv
import gzip
import os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "datos")
CONVENCIONAL = {"flujo", "presión", "cuota", "cupo", "reparto"}
PERIODOS = [("2015-2019", ("2015", "2016", "2017", "2018", "2019")), ("2020-2023", ("2020", "2021", "2022", "2023"))]
# El análisis se ocupa del lenguaje de la Cámara en su conjunto: no se desglosan resultados por grupo parlamentario.


def tasa(n, palabras):
    return 100000 * n / palabras if palabras else 0.0


def main():
    cod = dict(l.split() for l in open(os.path.join(D, "codigos_manual.txt"), encoding="utf-8"))
    cand = [x for x in csv.DictReader(open(os.path.join(D, "candidatos.tsv"), encoding="utf-8"), delimiter="\t")
            if x["dominio"] != "control"]
    for x in cand:
        x["codigo"] = cod[x["cand_id"]]
        x["estrato"] = "convencional" if x["lema"] in CONVENCIONAL else "marcada"
    sub = list(csv.DictReader(gzip.open(os.path.join(D, "subcorpus_M.tsv.gz"), "rt", encoding="utf-8"), delimiter="\t"))
    pal_can = Counter()
    pal_can_per = Counter()
    pal_anio = Counter()
    n_int = Counter()
    for s in sub:
        p = int(s["palabras"])
        pal_can[s["canarias"]] += p
        pal_can_per[(s["canarias"], s["anio"] >= "2020")] += p
        pal_anio[s["anio"]] += p
        n_int[s["canarias"]] += 1
    total_pal = sum(pal_anio.values())

    out = []
    w = out.append
    w(f"Subcorpus migratorio: {len(sub)} intervenciones, {total_pal} palabras")
    w(f"  con mención de Canarias: {n_int['si']} intervenciones, {pal_can['si']} palabras")
    w("")
    c = Counter(x["codigo"] for x in cand)
    w(f"Candidatos revisados a mano: {len(cand)} -> {dict(c)}")
    w(f"  Precisión del detector (U/total): {c['U'] / len(cand):.3f}")
    w(f"  Metáfora presente, usada o mencionada ((U+M)/total): {(c['U'] + c['M']) / len(cand):.3f}")
    heur = Counter((x["mencion_heur"], x["codigo"]) for x in cand)
    w(f"  Marca heurística de mención frente a código manual: {dict(heur)}")
    w("")
    w("Por dominio y código:")
    dom = defaultdict(Counter)
    for x in cand:
        dom[x["dominio"]][x["codigo"]] += 1
    for d, cc in sorted(dom.items(), key=lambda t: -sum(t[1].values())):
        tot = sum(cc.values())
        w(f"  {d:10s} total={tot:4d} U={cc['U']:4d} M={cc['M']:3d} L={cc['L']:3d} precisión={cc['U'] / tot:.2f}")
    w("")
    w("Usos (U) por lema:")
    lem = Counter((x["estrato"], x["dominio"], x["lema"]) for x in cand if x["codigo"] == "U")
    for k, v in sorted(lem.items(), key=lambda t: (t[0][0], -t[1])):
        w(f"  {k[0]:12s} {k[1]:10s} {k[2]:22s} {v}")
    w("")
    w("Por año (U marcada / U convencional / M), tasas por 100 000 palabras:")
    for a in sorted(pal_anio):
        um = sum(1 for x in cand if x["anio"] == a and x["codigo"] == "U" and x["estrato"] == "marcada")
        uc = sum(1 for x in cand if x["anio"] == a and x["codigo"] == "U" and x["estrato"] == "convencional")
        mm = sum(1 for x in cand if x["anio"] == a and x["codigo"] == "M")
        w(f"  {a} palabras={pal_anio[a]:7d} Umarc={um:3d} ({tasa(um, pal_anio[a]):5.1f}) "
          f"Uconv={uc:3d} ({tasa(uc, pal_anio[a]):5.1f}) M={mm:3d} ({tasa(mm, pal_anio[a]):5.1f})")
    w("")
    w("Por periodo (U marcada / U convencional / M), tasas por 100 000 palabras:")
    for lab, ys in PERIODOS:
        pw = sum(pal_anio[a] for a in ys)
        um = sum(1 for x in cand if x["anio"] in ys and x["codigo"] == "U" and x["estrato"] == "marcada")
        uc = sum(1 for x in cand if x["anio"] in ys and x["codigo"] == "U" and x["estrato"] == "convencional")
        mm = sum(1 for x in cand if x["anio"] in ys and x["codigo"] == "M")
        w(f"  {lab} palabras={pw:7d} Umarc={um:3d} ({tasa(um, pw):5.1f}) Uconv={uc:3d} ({tasa(uc, pw):5.1f}) M={mm:3d} ({tasa(mm, pw):5.1f})")
    w("")
    w("Canarias frente al resto (tasas por 100 000 palabras):")
    for can in ["si", "no"]:
        um = sum(1 for x in cand if x["canarias"] == can and x["codigo"] == "U" and x["estrato"] == "marcada")
        uc = sum(1 for x in cand if x["canarias"] == can and x["codigo"] == "U" and x["estrato"] == "convencional")
        mm = sum(1 for x in cand if x["canarias"] == can and x["codigo"] == "M")
        w(f"  canarias={can} palabras={pal_can[can]:8d} Umarc={um:3d} ({tasa(um, pal_can[can]):5.1f}) "
          f"Uconv={uc:3d} ({tasa(uc, pal_can[can]):5.1f}) M={mm:3d} ({tasa(mm, pal_can[can]):5.1f})")
    w("  Dominio de la metáfora marcada en intervenciones con Canarias:")
    w("   " + str(Counter((x["dominio"], x["lema"]) for x in cand
                          if x["canarias"] == "si" and x["codigo"] == "U" and x["estrato"] == "marcada").most_common()))
    w("  Metáfora marcada por periodo, Canarias frente al resto:")
    for per in (False, True):
        for can in ("si", "no"):
            um = sum(1 for x in cand if x["canarias"] == can and (x["anio"] >= "2020") == per
                     and x["codigo"] == "U" and x["estrato"] == "marcada")
            w(f"   {'2020-2023' if per else '2015-2019'} canarias={can} Umarc={um:3d} ({tasa(um, pal_can_per[(can, per)]):5.1f})")
    w("  Años de la metáfora marcada en intervenciones con Canarias:")
    w("   " + str(sorted(Counter(x["anio"] for x in cand
                                 if x["canarias"] == "si" and x["codigo"] == "U" and x["estrato"] == "marcada").items())))
    w("")
    w("Categoría de control: resultados en resultados_control.txt (07_control.py).")

    texto = "\n".join(out)
    open(os.path.join(BASE, "resultados.txt"), "w", encoding="utf-8").write(texto + "\n")
    with open(os.path.join(D, "candidatos_codificados.tsv"), "w", encoding="utf-8", newline="") as fh:
        campos = list(cand[0].keys())
        wr = csv.DictWriter(fh, fieldnames=campos, delimiter="\t")
        wr.writeheader()
        wr.writerows(cand)
    print(texto)


if __name__ == "__main__":
    main()
