"""SERCOP: Contrataciones Abiertas Ecuador (OCDS) – descarga masiva + filtro salud.

Fuente: https://datosabiertos.compraspublicas.gob.ec/PLATAFORMA/datos-abiertos
Endpoint de descarga masiva (descubierto en el JS público de la página):
  /PLATAFORMA/download?type=csv&year=AAAA&month=0&method=all   (0 = todos los meses)
  /PLATAFORMA/get-totals?year=AAAA&month=M&method=all            (conteo de procesos)
Cada zip trae: releases, tender, awards, contracts, suppliers, planning, metadata.
API puntual documentada: /PLATAFORMA/api/search_ocds y /PLATAFORMA/api/record?ocid=.
Licencia: CC BY 3.0 EC.

Tras descargar, `--filtrar-salud` genera tender_salud_AAAA.csv con procesos de
compradores de salud (MSP, IESS, hospitales, ARCSA, ISSFA/ISSPOL…) o cuyo objeto
menciona medicamentos, insumos médicos, reactivos, dispositivos, etc.
"""
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

ID = "sercop_ocds"
BASE = "https://datosabiertos.compraspublicas.gob.ec/PLATAFORMA"
COMPRADOR = r"salud|hospital|iess|seguridad social|issfa|isspol|arcsa|acess|centro de especialidades|dispensario|cruz roja|solca|inspi"
OBJETO = (r"medicament|f[aá]rmac|insumos? m[eé]dic|dispositivos? m[eé]dic|reactiv|laborator|vacuna|"
          r"jeringa|ox[ií]geno medicinal|antibi[oó]tic|sueros?|quir[uú]rg|odontol|"
          r"hemodi[aá]lisis|rayos x|tomograf|ecograf|ambulancia")


def filtrar(zip_ruta: Path, anio: int, destino: Path) -> Path | None:
    with zipfile.ZipFile(zip_ruta) as z:
        nombre = next((n for n in z.namelist() if n.startswith("tender_")), None)
        if not nombre:
            return None
        with z.open(nombre) as fh:
            t = pd.read_csv(fh, dtype=str, low_memory=False)
    texto = (t.get("title", "").fillna("") + " " + t.get("description", "").fillna("")).str.lower()
    comp = t.get("procuringEntity_name", pd.Series("", index=t.index)).fillna("").str.lower()
    m = comp.str.contains(COMPRADOR, regex=True) | texto.str.contains(OBJETO, regex=True)
    sal = destino / f"tender_salud_{anio}.csv"
    t[m].to_csv(sal, index=False)
    log.info("%d: %d de %d procesos de salud/medicamentos", anio, int(m.sum()), len(t))
    return sal


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--desde", type=int, default=2015)
    p.add_argument("--hasta", type=int, default=2026)
    p.add_argument("--formato", choices=["csv", "json", "xlsx"], default="csv")
    p.add_argument("--filtrar-salud", action="store_true")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    hechos = []
    anios = [2024] if args.muestra else range(args.desde, args.hasta + 1)
    for y in anios:
        mes = 1 if args.muestra else 0
        tot = s.get(f"{BASE}/get-totals", params={"year": y, "month": mes, "method": "all"}, timeout=60).json()
        log.info("%d (mes %s): %s procesos", y, mes or "todos", tot.get("count"))
        nombre = f"releases_{y}_enero.zip" if args.muestra else f"releases_{y}.zip"
        z = descargar(f"{BASE}/download", args.destino / args.formato / nombre, s,
                      params={"type": args.formato, "year": y, "month": mes, "method": "all"},
                      tam_minimo=1000)
        if z and args.formato == "csv" and (args.filtrar_salud or args.muestra):
            f = filtrar(z, y, args.destino)
            if f:
                hechos.append(f)
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
