"""OpenDengue (CC BY 4.0): casos de dengue de Ecuador nacional y provincial (Admin1).

Sustituto abierto de PAHO PLISA para series descargables: compila datos de la
OPS/PLISA y del MSP. Ecuador: Admin0 semanal/anual 1980-2024 y Admin1 semanal
(MSP 2013 y OPS 2018-2022, entre otras). Repositorio:
https://github.com/OpenDengue/master-repo (data/releases/V<x>/).
Detecta la versión más reciente disponible y filtra por país.
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

ID = "opendengue"
RAW = "https://raw.githubusercontent.com/OpenDengue/master-repo/main/data/releases/{v}/{f}_extract_{u}.zip"
VERSIONES = ["V2.0", "V1.5", "V1.4", "V1.3.1", "V1.3", "V1.2.2"]


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--pais", default="ECUADOR")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    version = next(v for v in VERSIONES
                   if s.head(RAW.format(v=v, f="Spatial", u=v.replace(".", "_")), timeout=30).ok)
    log.info("OpenDengue %s", version)
    hechos = []
    for f in ("Spatial", "Temporal"):
        url = RAW.format(v=version, f=f, u=version.replace(".", "_"))
        z = descargar(url, args.destino / version / url.rsplit("/", 1)[-1], s)
        if not z:
            continue
        with zipfile.ZipFile(z) as zf:
            nombre = next(n for n in zf.namelist() if n.endswith(".csv"))
            with zf.open(nombre) as fh:
                d = pd.read_csv(fh, low_memory=False)
        e = d[d["adm_0_name"].str.upper() == args.pais.upper()]
        salida = args.destino / f"{f.lower()}_{args.pais.lower()}_{version}.csv"
        e.to_csv(salida, index=False)
        e.to_parquet(salida.with_suffix(".parquet"), index=False)
        log.info("%s: %d filas para %s (%s a %s)", f, len(e), args.pais,
                 e["calendar_start_date"].min(), e["calendar_end_date"].max())
        hechos.append(salida)
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
