"""INEC: Censo de Población y Vivienda 2022 – microdatos (vivienda, hogar, población,
mortalidad, emigración).

Las bases se publican en https://www.censoecuador.gob.ec/data-censo-ecuador/
(SPSS, CSV y REDATAM; niveles cantón, sector y manzana) y en ANDA
(https://anda.inec.gob.ec/anda5/index.php/catalog/1085). Ambos portales
responden 403 desde la nube (2026-10-20), por lo que las URLs exactas de los
archivos NO están verificadas: el script rastrea las páginas y descarga los
enlaces que encuentre (ejecutar desde el Mac).

Sí verificados desde la nube (se bajan siempre):
- Guía de uso de la base: ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf
- Cuestionario censal 2022 (ecuadorencifras.gob.ec)
- Diccionario de variables CPV 2022 (copia publicada en HDX por iMMAP/3iS, CC0)

--nivel: canton (por defecto; es la base completa a nivel nacional con DPA hasta
parroquia), sector o manzana (excluye etnia, educación especial y OSIG).
--formato: spss (defecto) o csv.
"""
import html
import re
import sys
import urllib.parse as up
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

ID = "inec_censo2022"
PAGINAS = ["https://www.censoecuador.gob.ec/data-censo-ecuador/",
           "https://www.censoecuador.gob.ec/data-y-resultados/",
           "https://anda.inec.gob.ec/anda5/index.php/catalog/1085/get-microdata",
           "https://anda.inec.gob.ec/anda5/index.php/catalog/1085/related-materials"]
DOCS = {
    "5.GUIA_BASE_CPV_2022_v6.pdf": "https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf",
    "Cuestionario_censal_2022.pdf": "https://www.ecuadorencifras.gob.ec/documentos/web-inec/CPV_2022/Doc/Cuestionario%20censal%202022.pdf",
    "4_DICCIONARIO_DE_VARIABLES_CPV_2022.xlsx": "https://data.humdata.org/dataset/7b84a1ce-68bb-4da2-88c8-7be7803314ff/resource/40c95fb6-8205-4234-a05e-0db2f73dae9c/download/4_diccionario_de_variables_cpv_2022.xlsx",
}
EXT = re.compile(r"\.(zip|rar|7z|csv|sav|dta|xlsx)(\?|$)", re.I)
TABLAS = re.compile(r"vivienda|hogar|poblaci|mortalidad|emigraci|persona|cpv|censo", re.I)


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--nivel", choices=["canton", "sector", "manzana"], default="canton")
    p.add_argument("--formato", choices=["spss", "csv"], default="spss")
    p.add_argument("--solo-docs", action="store_true", help="Solo guía, cuestionario y diccionario")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    hechos = [descargar(u, args.destino / "documentacion" / n, s) for n, u in DOCS.items()]
    if args.solo_docs or args.muestra:
        if args.muestra:
            copiar_muestra(ID, [h for h in hechos if h and h.suffix == ".xlsx"])
        return
    enlaces = set()
    for pag in PAGINAS:
        try:
            r = s.get(pag, timeout=60)
        except Exception as e:  # noqa: BLE001
            log.error("no responde %s: %s", pag, e)
            continue
        if r.status_code != 200:
            log.error("HTTP %s en %s (¿geobloqueo? ejecutar desde el Mac)", r.status_code, pag)
            continue
        for h in re.findall(r'href="([^"]+)"', r.text):
            u = up.urljoin(pag, html.unescape(h))
            if EXT.search(u) or "/download/" in u:
                enlaces.add(u)
    sel = []
    for u in sorted(enlaces):
        n = up.unquote(u).lower()
        if not TABLAS.search(n):
            continue
        if args.formato == "spss" and not re.search(r"spss|\.sav|/download/", n):
            continue
        if args.formato == "csv" and not re.search(r"csv|/download/", n):
            continue
        if args.nivel != "canton" and args.nivel not in n:
            continue
        if args.nivel == "canton" and re.search(r"manzana|sector", n):
            continue
        sel.append(u)
    (args.destino / "urls_encontradas.txt").parent.mkdir(parents=True, exist_ok=True)
    (args.destino / "urls_encontradas.txt").write_text("\n".join(sorted(enlaces)) + "\n", encoding="utf-8")
    log.info("%d enlaces totales, %d seleccionados", len(enlaces), len(sel))
    if not sel:
        log.error("No se encontraron bases. Revise urls_encontradas.txt o descargue manualmente "
                  "desde https://www.censoecuador.gob.ec/data-censo-ecuador/")
        sys.exit(2)
    for u in sel:
        nombre = up.unquote(u.split("?")[0].rstrip("/").rsplit("/", 1)[-1]) or "archivo.zip"
        descargar(u, args.destino / args.nivel / nombre, s)


if __name__ == "__main__":
    main()
