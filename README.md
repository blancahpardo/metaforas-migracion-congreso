# Metáforas de la migración en el Congreso de los Diputados (2015-2023)

**Datos, instrumentos y *scripts* del análisis de metáforas de la migración en los plenos del Congreso a partir de ParlaMint-ES 5.0**

Conjunto de datos y código que acompaña a la comunicación «"Flujos", "invasión" y "acogida": la metáfora de la migración en el Congreso de los Diputados», presentada en el Congreso Internacional Comunicáfrica (Universidad de Las Palmas de Gran Canaria, 7-9 de abril de 2027).

- **Autoría:** Blanca Hernández Pardo (Universidad Pontificia Comillas), ORCID [0000-0001-9005-7577](https://orcid.org/0000-0001-9005-7577)
- **Licencia:** CC BY 4.0 (véase [`LICENSE`](LICENSE))
- **Versión:** 1.0.0
- **DOI:** [10.5281/zenodo.25397967](https://doi.org/10.5281/zenodo.25397967)

---

## 1. Qué contiene este repositorio

```
metaforas-migracion-congreso/
├── README.md
├── LICENSE
├── CITATION.cff                     · cómo citar este conjunto de datos
├── .zenodo.json                     · metadatos para el archivado en Zenodo (DOI)
├── CHANGELOG.md
├── docs/
│   ├── Metodologia.md               · corpus, subcorpus, detector y codificación
│   └── Libro_de_codigos.md          · criterios U/M/L y casos límite
└── analisis/
    ├── 01_extraer_intervenciones.py · ParlaMint-ES → tabla de intervenciones
    ├── 02_detectar_metaforas.py     · subcorpus migratorio y candidatos
    ├── 03_resultados.py             · cruce con la codificación y tasas
    ├── 04_doble_codificacion.py     · muestra ciega del 20 % y kappa de Cohen
    ├── 06_aplicar_revision.py       · aplica la revisión de la autora y recalcula
    ├── 07_control.py                · categoría de control (acogida): muestra ciega, kappa, revisión y resultados
    ├── inventario_lexico.tsv        · siete dominios de origen + control
    ├── resultados.txt               · resultados con la codificación definitiva
    ├── resultados_primera_pasada.txt
    ├── kappa.txt                    · acuerdo de la doble codificación ciega
    ├── doble_codificacion_muestra.xlsx
    ├── revision_codificacion.xlsx   · revisión completa con justificaciones
    ├── resultados_control.txt       · resultados de la categoría de control (acogida)
    ├── resultados_control_primera_pasada.txt
    ├── kappa_control.txt            · acuerdo de la codificación ciega de la categoría de control
    ├── control_muestra_ciega.xlsx
    ├── control_revision.xlsx        · revisión completa de la categoría de control
    └── datos/
        ├── subcorpus_M.tsv.gz       · metadatos de las 1032 intervenciones del subcorpus
        ├── candidatos.tsv           · 928 candidatos (557 de los siete dominios + 371 de control)
        ├── revision_contextos.txt   · contexto de cada candidato tal como se leyó
        ├── codigos_primera_pasada.txt · primera pasada (asistida por IA)
        ├── codigos_manual.txt       · codificación definitiva U/M/L
        ├── cambios_revision.tsv     · los 23 cambios de la revisión
        ├── codigos_control_primera_pasada.txt
        ├── codigos_control.txt      · codificación definitiva H/R/I/V/L de la categoría de control
        └── candidatos_codificados.tsv
```

## 2. Corpus de origen

Los datos derivan de **ParlaMint-ES**, componente español de *Multilingual comparable corpora of parliamentary debates ParlaMint 5.0* (Erjavec *et al.*, 2025, http://hdl.handle.net/11356/2004), publicado con licencia CC BY 4.0. Cubre las sesiones plenarias del Congreso de los Diputados del 1 de enero de 2015 al 23 de febrero de 2023. Los contextos citados en `candidatos.tsv` y `revision_contextos.txt` son fragmentos de esas transcripciones.

El fichero completo de intervenciones (39 MB) no se incluye: se regenera con el paso 1 a partir del paquete `ParlaMint-ES.tgz` (MD5 `2ba1216f3fcf1300ee74f50efe42ec6a`).

## 3. Cómo reproducir el análisis

Requisitos: Python 3 con `lxml` y `openpyxl`.

Los pasos 4 a 7 se pueden ejecutar directamente con los ficheros de este repositorio (usan `datos/subcorpus_M.tsv.gz`, `datos/candidatos.tsv` y las codificaciones incluidas); la descarga de ParlaMint-ES y los pasos 2 y 3 solo hacen falta para rehacer la detección desde el corpus original. Todos los comandos se lanzan desde la raíz del repositorio.

1. Descargue `ParlaMint-ES.tgz` de http://hdl.handle.net/11356/2004 y descomprímalo en `~/parlamint`.
2. `python3 analisis/01_extraer_intervenciones.py`
3. `python3 analisis/02_detectar_metaforas.py`
4. `python3 analisis/03_resultados.py` (usa la codificación definitiva de `datos/codigos_manual.txt`)
5. `python3 analisis/04_doble_codificacion.py kappa` (acuerdo entre codificaciones)
6. `python3 analisis/06_aplicar_revision.py` (aplica la revisión y recalcula; requiere `openpyxl`)
7. `python3 analisis/07_control.py resultados` (categoría de control con la revisión aplicada)

## 4. Codificación

Cada candidato se codificó como uso asumido por el orador (U), mención (M: el orador atribuye la metáfora a otros sin hacerla suya, la cita con distancia, la rechaza o niega el marco) o sentido no pertinente (L), con los criterios de [`docs/Libro_de_codigos.md`](docs/Libro_de_codigos.md).

1. **Primera pasada (557 candidatos):** codificación asistida por un modelo de lenguaje (Claude, de Anthropic). Se conserva intacta en `analisis/datos/codigos_primera_pasada.txt` y `analisis/resultados_primera_pasada.txt`.
2. **Doble codificación ciega (112 candidatos, 20 %, estratificada por dominio, semilla 2027):** Blanca Hernández Pardo, sin acceso a la primera pasada. Acuerdo observado: 97,3 %; **kappa de Cohen = 0,95** (`analisis/kappa.txt`; hoja «Muestra_ciega» de `doble_codificacion_muestra.xlsx`, con las notas de la codificadora).
3. **Revisión completa (557 candidatos):** Blanca Hernández Pardo revisó todos los casos y corrigió 23 códigos, cada uno con su justificación (`revision_codificacion.xlsx` y `analisis/datos/cambios_revision.tsv`). La codificación definitiva está en `analisis/datos/codigos_manual.txt`.

4. **Categoría de control (371 apariciones de *acogida*, *acoger*, *acogimiento*, *travesía* y *trayecto*):** mismo procedimiento con los códigos H (hospitalidad asumida), R (atribuida o rechazada), I (institucional), V (viaje) y L (no pertinente). Codificación ciega del 20 % (75 casos): acuerdo del 76 %, kappa = 0,57 (`analisis/kappa_control.txt`); revisión completa de los 371 casos con 62 correcciones (`analisis/control_revision.xlsx`).

## 5. Resultados principales

El análisis se ocupa del lenguaje de la Cámara en su conjunto y no desglosa los resultados por grupo parlamentario. Codificación definitiva: 373 usos, 95 menciones y 89 no pertinentes (precisión del detector: 0,67). La metáfora convencional de gestión (*flujo*, *presión migratoria*, *cuota*, *cupo*, *reparto*) suma 250 usos (21,8 por cada 100 000 palabras) y la marcada (*avalancha*, *oleada*, *invasión*, *asalto*…), 123 (10,7). Entre 2015-2019 y 2020-2023, la marcada pasa de 3,4 a 19,6 y la convencional baja de 28,1 a 14,2; la hospitalidad asumida cae de 28,4 a 6,1. En las intervenciones que mencionan Canarias, la metáfora marcada alcanza 20,7 frente a 8,4 en el resto. Detalle completo en [`analisis/resultados.txt`](analisis/resultados.txt) y [`analisis/resultados_control.txt`](analisis/resultados_control.txt).

Los ficheros de datos y los *scripts* no incluyen el nombre del orador ni su afiliación política. Cada intervención conserva su identificador de ParlaMint-ES (columna `id`), de modo que el análisis puede reproducirse y contrastarse con el corpus de origen.

## 6. Cómo citar

> Hernández Pardo, B. (2026). *Metáforas de la migración en el Congreso de los Diputados (2015-2023): datos, instrumentos y scripts a partir de ParlaMint-ES 5.0* (Versión 1.0.0) [Conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.25397967

También puede usarse [`CITATION.cff`](CITATION.cff) o el botón «Cite this repository» de GitHub.

## 7. Referencias

Erjavec, T., Kopp, M., Kuzman Pungeršek, T., Ljubešić, N., Ogrodniczuk, M., Osenova, P., Agirrezabal, M., Agnoloni, T., Aires, J., Albini, M., Alkorta, J., Antiba-Cartazo, I., Arrieta, E., Barcala, M., Bardanca, D., Barkarson, S., Bartolini, R., Battistoni, R., Bel, N., … Fišer, D. (2025). *Multilingual comparable corpora of parliamentary debates ParlaMint 5.0* [Conjunto de datos]. CLARIN.SI. http://hdl.handle.net/11356/2004

Mendelsohn, J. y Budak, C. (2025). When people are floods: Analyzing dehumanizing metaphors in immigration discourse with large language models. En *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 8079-8103). Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.acl-long.398

Montagut, M. y Moragas-Fernández, C. M. (2020). The European refugee crisis discourse in the Spanish press: Mapping humanization and dehumanization frames through metaphors. *International Journal of Communication*, *14*, 69-91. https://ijoc.org/index.php/ijoc/article/view/10626
