"""Rastreador genérico de páginas de operaciones del INEC (ecuadorencifras.gob.ec).

Las operaciones del INEC publican una página vigente y páginas por año
(`<slug>-AAAA/`) más una página `-informacion-historica/`. Este módulo recorre
esas páginas, extrae enlaces a archivos (zip/rar/csv/xlsx/sav/dta/pdf) y
filtra los que corresponden a bases de datos y diccionarios.
"""
from __future__ import annotations

import html
import re
import sys
import urllib.parse as up
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import copiar_muestra, descargar, log, sesion  # noqa: E402

BASE = "https://www.ecuadorencifras.gob.ec"
EXT = r"\.(zip|rar|7z|csv|xlsx?|sav|dta|pdf)$"
# Patrones de archivos útiles por defecto (bases y diccionarios)
PATRON_DATOS = re.compile(r"(datos?_?abiertos|bdd|base|bases|csv|spss|_r\.zip|dicc?ionario)", re.I)


def enlaces(s, url: str) -> tuple[list[str], list[str]]:
    """Devuelve (archivos, paginas_internas) enlazados desde `url`."""
    try:
        r = s.get(url, timeout=60)
    except Exception as e:  # noqa: BLE001
        log.warning("no se pudo leer %s: %s", url, e)
        return [], []
    if r.status_code != 200:
        log.warning("HTTP %s en %s", r.status_code, url)
        return [], []
    hrefs = {html.unescape(h).strip() for h in re.findall(r'href="([^"]+)"', r.text)}
    archivos, paginas = [], []
    for h in hrefs:
        h = up.urljoin(url, h)
        if "ecuadorencifras.gob.ec" not in h:
            continue
        h = re.sub(r"(?<!:)//+", "/", h).split("#")[0]
        if re.search(EXT, h.split("?")[0], re.I):
            archivos.append(h)
        elif "/wp-" not in h and not re.search(r"\.(css|js|png|jpg|gif)$|/feed/?$", h):
            paginas.append(h.rstrip("/") + "/")
    return sorted(set(archivos)), sorted(set(paginas))


def anio_de(url: str) -> int | None:
    u = up.unquote(url)
    m = re.findall(r"(?<!\d)(20[0-2]\d|199\d)(?!\d)", u)
    if not m:  # p. ej. 201812_Diccionario (AAAAMM)
        m = re.findall(r"(?<!\d)(20[0-2]\d)(?:0[1-9]|1[0-2])(?!\d)", u)
    return int(m[-1]) if m else None


def rastrear(slugs: list[str], token: str | list[str], desde: int, hasta: int,
             patron: re.Pattern = PATRON_DATOS, excluir: re.Pattern | None = None) -> list[str]:
    """Recorre las páginas `slugs` (y las páginas enlazadas que contengan `token`)."""
    s = sesion()
    tokens = [token] if isinstance(token, str) else token
    vistos, por_ver, archivos = set(), [f"{BASE}/{x.strip('/')}/" for x in slugs], set()
    for y in range(desde, hasta + 1):
        for x in slugs:
            por_ver.append(f"{BASE}/{x.strip('/')}-{y}/")
    while por_ver:
        u = por_ver.pop(0)
        if u in vistos:
            continue
        vistos.add(u)
        arch, pags = enlaces(s, u)
        archivos.update(arch)
        for p in pags:
            if any(k in p for k in tokens) and p not in vistos and len(vistos) < 150:
                por_ver.append(p)
    sel = []
    for a in sorted(archivos):
        nombre = up.unquote(a.rsplit("/", 1)[-1])
        if not patron.search(nombre) and not patron.search(up.unquote(a)):
            continue
        if excluir and excluir.search(up.unquote(a)):
            continue
        y = anio_de(a)
        if y is not None and not (desde <= y <= hasta):
            continue
        sel.append(a)
    return sel


CSV = re.compile(r"datos?[_ %20]*abiertos|csv", re.I)
SPSS = re.compile(r"spss|\.sav$|stata|[._]dta(\.zip)?$", re.I)
R_ = re.compile(r"(_|\b)R(_vf)?\.zip$|_R_", re.I)
DIC = re.compile(r"dicc?ionario", re.I)


def elegir_formato(urls: list[str], formato: str) -> list[str]:
    """Por año elige un formato. `spss` (por defecto) conserva códigos DPA;
    los 'datos abiertos' CSV del INEC traen etiquetas de texto en lugar de códigos."""
    if formato == "todos":
        return urls
    grupos: dict = {}
    for u in urls:
        grupos.setdefault(anio_de(u), []).append(u)
    sel = []
    for _, us in sorted(grupos.items(), key=lambda kv: kv[0] or 0):
        nom = {u: up.unquote(u.rsplit("/", 1)[-1]) for u in us}
        dic = [u for u in us if DIC.search(nom[u])]
        csv = [u for u in us if CSV.search(nom[u]) and not DIC.search(nom[u])]
        spss = [u for u in us if SPSS.search(nom[u]) and not DIC.search(nom[u])]
        base = [u for u in us if u not in dic + csv and not R_.search(nom[u])]
        if formato == "csv":
            datos = csv or spss or base
        else:
            solo_spss = [u for u in spss if re.search(r"spss|\.sav$", nom[u], re.I)]
            datos = solo_spss or spss or [u for u in base if u not in csv] or csv
        sel += datos + dic
    return sel


def estimar_mb(urls: list[str]) -> float:
    s = sesion()
    total = 0
    for u in urls:
        try:
            h = s.head(u, timeout=60, allow_redirects=True)
            total += int(h.headers.get("Content-Length", 0))
        except Exception:  # noqa: BLE001
            pass
    return total / 1e6


def ejecutar(id_fuente: str, slugs: list[str], token, args,
             patron: re.Pattern = PATRON_DATOS, excluir: re.Pattern | None = None) -> list[Path]:
    urls = rastrear(slugs, token, args.desde, args.hasta, patron, excluir)
    urls = elegir_formato(urls, getattr(args, "formato", "spss"))
    log.info("%s: %d archivos candidatos", id_fuente, len(urls))
    lista = args.destino / "urls_encontradas.txt"
    args.destino.mkdir(parents=True, exist_ok=True)
    lista.write_text("\n".join(urls) + "\n", encoding="utf-8")
    if getattr(args, "solo_listar", False):
        for u in urls:
            print(u)
        print(f"# total estimado: {estimar_mb(urls):.1f} MB")
        return []
    s = sesion()
    hechos = []
    if args.muestra:
        # el archivo más pequeño (normalmente el diccionario) como prueba
        urls = sorted(urls, key=lambda u: estimar_mb([u]))[:1]
    for u in urls:
        y = anio_de(u) or "sin_anio"
        ruta = args.destino / str(y) / up.unquote(u.rsplit("/", 1)[-1])
        r = descargar(u, ruta, s)
        if r:
            hechos.append(r)
    if args.muestra:
        copiar_muestra(id_fuente, hechos)
    return hechos


def parser_inec(id_fuente: str, desc: str, desde: int, hasta: int):
    from comun import parser_base
    p = parser_base(id_fuente, desc)
    p.add_argument("--desde", type=int, default=desde)
    p.add_argument("--hasta", type=int, default=hasta)
    p.add_argument("--solo-listar", action="store_true",
                   help="Solo lista URLs encontradas y estima el tamaño total")
    p.add_argument("--formato", choices=["spss", "csv", "todos"], default="spss",
                   help="spss (por defecto, conserva códigos DPA), csv (datos abiertos con "
                        "etiquetas de texto) o todos")
    return p


EXCLUIR_DEF = re.compile(r"Tabulad|Sintaxis|Formulario|Ficha|Anuario|Bibliotecas|Graficos|\.pdf$", re.I)


def main_simple(id_fuente: str, doc: str, slugs: list[str], tokens: list[str],
                desde: int, hasta: int, excluir: re.Pattern = EXCLUIR_DEF,
                patron: re.Pattern = PATRON_DATOS) -> None:
    """Punto de entrada estándar para un descargador INEC basado en páginas."""
    from comun import configurar_log
    args = parser_inec(id_fuente, doc, desde, hasta).parse_args()
    configurar_log(id_fuente)
    ejecutar(id_fuente, slugs, tokens or ["__ninguno__"], args, patron, excluir)
