"""Paso 2. Detecta candidatos metafóricos en el subcorpus migratorio de ParlaMint-ES.

Subcorpus migratorio (M): intervenciones de diputados (rol «regular») que el
clasificador CAP de ParlaMint 5.0 etiqueta como «immig» o que contienen al menos
tres menciones de un referente migratorio (REFERENTE).

Un candidato es una forma del inventario (inventario_lexico.tsv) con un
referente migratorio a 15 palabras o menos, que no cae en las exclusiones
fijadas de antemano. Cada candidato recibe una marca heurística de mención
(comillas o verbo metalingüístico cercano), que luego se revisa a mano.

Salidas: datos/subcorpus_M.tsv.gz y datos/candidatos.tsv
"""
import csv
import gzip
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)

REFERENTE = re.compile(
    r"\b(inmigra\w*|migra(?:nte|ntes|ción|ciones|torio|toria|torios|torias)|emigra\w*|"
    r"refugiad\w*|asilo|solicitantes? de (?:asilo|protección)|extranjer\w*|pateras?|"
    r"cayucos?|irregulares?|menores no acompañados|menas?|personas|llegadas?|fronteras?)\b",
    re.I)
# Referente estricto, para delimitar el subcorpus (sin «personas», «llegadas», «fronteras»).
REFERENTE_ESTRICTO = re.compile(
    r"\b(inmigra\w*|migra(?:nte|ntes|ción|ciones|torio|toria|torios|torias)|emigra\w*|"
    r"refugiad\w*|asilo|solicitantes? de (?:asilo|protección)|extranjer\w*|pateras?|"
    r"cayucos?|irregulares?|menores no acompañados|menas?)\b", re.I)
CANARIAS = re.compile(
    r"\b(Canarias|canari[oa]s|Arguineguín|Gran Canaria|Tenerife|Lanzarote|Fuerteventura|"
    r"El Hierro|La Restinga)\b")
EXCLUSIONES = [
    re.compile(p, re.I) for p in [
        r"invasi[óo]n (?:rusa|de Ucrania|de Irak|militar)", r"invad\w* Ucrania",
        r"ola de (?:calor|fr[íi]o|contagios|incendios|covid)", r"(?:primera|segunda|tercera|cuarta|quinta|sexta) ola",
        r"cupo vasco", r"presi[óo]n (?:fiscal|arterial|asistencial|hospitalaria|tributaria|sobre el Gobierno)",
        r"flujos? de (?:caja|efectivo|informaci[óo]n|cr[ée]dito|capital)", r"flujos? financier",
        r"reparto de (?:esca[ñn]os|fondos|competencias|la riqueza|dividendos)",
        r"marea (?:blanca|verde|negra)", r"cuotas? (?:de aut[óo]nomos|de la Seguridad Social|pesquera|l[áa]ctea)",
        r"colapso (?:econ[óo]mico|sanitario|del sistema sanitario)",
    ]]
MENCION = re.compile(
    r"(«|»|\"|“|”|hablar de|habla(?:n|s)? de|hablando de|llam(?:an|a|ar|ado|ada|en)|"
    r"calific\w* de|palabra|t[ée]rmino|expresi[óo]n|vocabulario|lenguaje|ret[óo]rica|"
    r"lo que ustedes|mal llamad|no es (?:una|un)|no hay (?:ninguna|ning[úu]n)|"
    r"no existe (?:ninguna|ning[úu]n)|ni (?:una|un) )", re.I)
VENTANA_REF = 15
VENTANA_CTX = 30


def cargar_inventario():
    inv = []
    with open(os.path.join(BASE, "inventario_lexico.tsv"), encoding="utf-8") as fh:
        for fila in csv.DictReader(fh, delimiter="\t"):
            inv.append((fila["dominio"], fila["ejemplo"], re.compile(r"\b(?:%s)\b" % fila["patron"], re.I)))
    return inv


def main():
    inv = cargar_inventario()
    entrada = gzip.open(os.path.join(BASE, "datos", "intervenciones.tsv.gz"), "rt", encoding="utf-8")
    sub = gzip.open(os.path.join(BASE, "datos", "subcorpus_M.tsv.gz"), "wt", encoding="utf-8", newline="")
    cand = open(os.path.join(BASE, "datos", "candidatos.tsv"), "w", encoding="utf-8", newline="")
    ws = csv.writer(sub, delimiter="\t")
    wc = csv.writer(cand, delimiter="\t")
    ws.writerow(["id", "fecha", "anio", "legislatura", "tema_cap", "canarias", "palabras"])
    wc.writerow(["cand_id", "id", "fecha", "anio", "tema_cap", "canarias",
                 "dominio", "lema", "forma", "mencion_heur", "contexto"])
    k = 0
    for x in csv.DictReader(entrada, delimiter="\t"):
        if x["rol"] != "regular":
            continue
        texto = x["texto"]
        if not (x["tema_cap"] == "immig" or len(REFERENTE_ESTRICTO.findall(texto)) >= 3):
            continue
        can = "si" if CANARIAS.search(texto) else "no"
        ws.writerow([x["id"], x["fecha"], x["anio"], x["legislatura"],
                     x["tema_cap"], can, x["palabras"]])
        # posiciones de palabra para medir distancias
        palabras = [(m.start(), m.end()) for m in re.finditer(r"\S+", texto)]
        inicios = [p[0] for p in palabras]

        def idx(pos):
            import bisect
            return max(0, bisect.bisect_right(inicios, pos) - 1)

        refs = [idx(m.start()) for m in REFERENTE.finditer(texto)]
        vistos = set()
        for dominio, lema, patron in inv:
            for m in patron.finditer(texto):
                if m.start() in vistos:
                    continue
                i = idx(m.start())
                if not any(abs(i - r) <= VENTANA_REF and not (palabras[r][0] <= m.start() < palabras[r][1])
                           for r in refs):
                    continue
                a = palabras[max(0, i - VENTANA_CTX)][0]
                b = palabras[min(len(palabras) - 1, i + VENTANA_CTX)][1]
                ctx = texto[a:b]
                loc = texto[palabras[max(0, i - 4)][0]:palabras[min(len(palabras) - 1, i + 4)][1]]
                if any(e.search(loc) for e in EXCLUSIONES):
                    continue
                vistos.add(m.start())
                pre = texto[palabras[max(0, i - 6)][0]:m.end() + 2]
                k += 1
                wc.writerow([f"c{k:05d}", x["id"], x["fecha"], x["anio"],
                             x["tema_cap"], can, dominio, lema, m.group(0),
                             "si" if MENCION.search(pre) else "no",
                             ctx[:m.start() - a] + "[[" + m.group(0) + "]]" + ctx[m.end() - a:]])
    sub.close()
    cand.close()
    print(k, "candidatos")


if __name__ == "__main__":
    main()
