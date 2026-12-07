"""Descarga de conjuntos de datos CKAN de datosabiertos.gob.ec.

Metadatos: API primaria (datosabiertos.gob.ec) o, si bloquea, el espejo
AmeriGEOSS (solo metadatos). Los archivos se bajan de su URL original: si es
datosabiertos.gob.ec hace falta una IP de Ecuador (`descargar_desde_mac`).
Enlaces Nextcloud (`.../index.php/s/<token>`, usados por MSP y SNGR) se
convierten a `.../index.php/s/<token>/download`.
"""
from __future__ import annotations

import re
import sys
import urllib.parse as up
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

APIS = [("primaria", "https://datosabiertos.gob.ec/api/3/action/package_show"),
        ("espejo_amerigeoss", "https://data.amerigeoss.org/api/3/action/package_show")]
MESES = {m: i + 1 for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
     "septiembre", "octubre", "noviembre", "diciembre"])}
MESES["setiembre"] = 9


def metadatos(dataset: str, s=None) -> tuple[str, dict]:
    s = s or sesion()
    for nombre, api in APIS:
        try:
            r = s.get(api, params={"id": dataset}, timeout=60)
            if r.ok and r.json().get("success"):
                return nombre, r.json()["result"]
            log.warning("%s: HTTP %s", nombre, r.status_code)
        except Exception as e:  # noqa: BLE001
            log.warning("%s no responde: %s", nombre, e)
    raise RuntimeError(f"No se pudieron leer metadatos de {dataset}")


def periodo(texto: str) -> int | None:
    """Devuelve AAAAMM a partir de nombres como '_202503', 'junio_2025' o '2024'."""
    t = up.unquote(texto).lower()
    m = re.search(r"(?<!\d)(20[12]\d)[-_]?(0[1-9]|1[0-2])(?!\d)", t)
    if m:
        return int(m.group(1)) * 100 + int(m.group(2))
    for mes, n in MESES.items():
        m = re.search(mes + r"[^0-9]{0,3}(20[12]\d)", t)
        if m:
            return int(m.group(1)) * 100 + n
    m = re.search(r"(?<!\d)(20[12]\d)(?!\d)", t)
    return int(m.group(1)) * 100 if m else None


def url_real(u: str) -> str:
    if re.search(r"/index\.php/s/[A-Za-z0-9]+/?$", u):
        return u.rstrip("/") + "/download"
    return u


def nombre_archivo(rec: dict) -> str:
    base = up.unquote(rec["url"].split("?")[0].rstrip("/").rsplit("/", 1)[-1])
    if base in ("download", "") or "." not in base:
        ext = (rec.get("format") or "bin").strip().lower().strip(".") or "bin"
        base = re.sub(r"[^\w\-]+", "_", rec.get("name") or rec["id"]).strip("_") + "." + ext
    return base


def corregir_extension(ruta: Path) -> Path:
    """Algunos recursos declarados CSV son XLSX/ZIP (p. ej. Nextcloud del SNGR)."""
    with open(ruta, "rb") as f:
        cab = f.read(4)
    if cab[:2] != b"PK" or ruta.suffix.lower() in (".zip", ".xlsx", ".ods", ".docx"):
        return ruta
    import zipfile
    with zipfile.ZipFile(ruta) as z:
        nombres = z.namelist()
    ext = ".xlsx" if any(n.startswith("xl/") for n in nombres) else (
        ".ods" if "content.xml" in nombres else ".zip")
    nueva = ruta.with_suffix(ext)
    ruta.rename(nueva)
    log.info("extensión corregida: %s -> %s", ruta.name, nueva.name)
    return nueva


def ejecutar(id_fuente: str, datasets: list[str], args, incluir: str | None = None,
             excluir: str | None = None) -> list[Path]:
    s = sesion()
    hechos, inventario = [], []
    for ds in datasets:
        origen, d = metadatos(ds, s)
        log.info("%s: %d recursos (metadatos de %s)", ds, len(d["resources"]), origen)
        recs = []
        for r in d["resources"]:
            txt = f"{r.get('name', '')} {r['url']}"
            if incluir and not re.search(incluir, txt, re.I):
                continue
            if excluir and re.search(excluir, txt, re.I):
                continue
            per = periodo(txt)
            if per and (args.desde and per < args.desde * (100 if args.desde < 9999 else 1)):
                continue
            if per and (args.hasta and per > (args.hasta * 100 + 12 if args.hasta < 9999 else args.hasta)):
                continue
            recs.append((per, r))
        for per, r in recs:
            inventario.append(f"{ds}\t{per or ''}\t{r.get('name')}\t{r.get('format')}\t{r.get('size') or ''}\t{r['url']}")
        if args.muestra:
            recs = sorted(recs, key=lambda x: int(x[1].get("size") or 1e12))[:1]
        if args.solo_listar:
            continue
        for per, r in recs:
            ruta = args.destino / ds / nombre_archivo(r)
            corregidas = [ruta.with_suffix(e) for e in (".xlsx", ".ods", ".zip") if ruta.with_suffix(e) != ruta]
            previa = next((c for c in corregidas if c.exists()), None)
            if previa:
                log.info("ya existe, se salta: %s", previa)
                hechos.append(previa)
                continue
            res = descargar(url_real(r["url"]), ruta, s, tam_minimo=100)
            if res:
                hechos.append(corregir_extension(res))
    args.destino.mkdir(parents=True, exist_ok=True)
    (args.destino / "recursos_ckan.tsv").write_text(
        "dataset\tperiodo\trecurso\tformato\ttamano_bytes\turl\n" + "\n".join(inventario) + "\n",
        encoding="utf-8")
    if args.solo_listar:
        print("\n".join(inventario))
        tot = sum(int(x.split("\t")[4] or 0) for x in inventario)
        print(f"# {len(inventario)} recursos; tamaño declarado {tot / 1e6:.1f} MB")
    if args.muestra:
        copiar_muestra(id_fuente, hechos)
    return hechos


def main_ckan(id_fuente: str, doc: str, datasets: list[str], incluir: str | None = None,
              excluir: str | None = None, periodo_ayuda: str = "AAAA o AAAAMM") -> None:
    p = parser_base(id_fuente, doc)
    p.add_argument("--desde", type=int, default=None, help=f"Período inicial ({periodo_ayuda})")
    p.add_argument("--hasta", type=int, default=None, help=f"Período final ({periodo_ayuda})")
    p.add_argument("--solo-listar", action="store_true")
    args = p.parse_args()
    configurar_log(id_fuente)
    hechos = ejecutar(id_fuente, datasets, args, incluir, excluir)
    if not args.solo_listar and not hechos:
        log.error("%s: nada descargado. Si el host es datosabiertos.gob.ec, ejecutar desde el Mac "
                  "(IP de Ecuador).", id_fuente)
        sys.exit(2)
