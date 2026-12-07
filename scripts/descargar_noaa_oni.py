"""NOAA CPC: Índice Oceánico El Niño (ONI, ERSSTv5) y Niño 1+2 (costa de Ecuador/Perú).

Fuentes (verificadas 2026-10-20):
  https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt       ONI trimestral móvil 1950-
  https://psl.noaa.gov/data/correlation/oni.data                 ONI en matriz año × mes
  https://www.cpc.ncep.noaa.gov/data/indices/sstoi.indices       SST Niño 1+2, 3, 4, 3.4 mensual
Se reescriben siempre (archivos pequeños) y se convierten a CSV/parquet largos.
"""
import io
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, log, parser_base, sesion  # noqa: E402

ID = "noaa_oni"
ONI = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
SST = "https://www.cpc.ncep.noaa.gov/data/indices/sstoi.indices"


def main():
    args = parser_base(ID, __doc__).parse_args()
    configurar_log(ID)
    s = sesion()
    args.destino.mkdir(parents=True, exist_ok=True)
    hechos = []
    for nombre, url in (("oni", ONI), ("sstoi", SST)):
        r = s.get(url, timeout=60)
        r.raise_for_status()
        (args.destino / url.rsplit("/", 1)[-1]).write_text(r.text)
        df = pd.read_csv(io.StringIO(r.text), sep=r"\s+")
        if nombre == "sstoi":
            df.columns = ["YR", "MON", "NINO1+2", "ANOM_12", "NINO3", "ANOM_3", "NINO4", "ANOM_4",
                          "NINO3.4", "ANOM_34"]
        sal = args.destino / f"{nombre}.csv"
        df.to_csv(sal, index=False)
        df.to_parquet(sal.with_suffix(".parquet"), index=False)
        log.info("%s: %d filas, último %s", nombre, len(df), df.iloc[-1].tolist()[:3])
        hechos.append(sal)
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
