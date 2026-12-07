"""NASA FIRMS: focos de fuego activos de Ecuador (MODIS 1 km, VIIRS 375 m).

Archivo anual por país, público y sin clave (verificado 2026-10-20):
  https://firms.modaps.eosdis.nasa.gov/data/country/<sensor>/<AAAA>/<sensor>_<AAAA>_Ecuador.csv
  sensores: modis (2000-), viirs-snpp (2012-), viirs-noaa20 (2018-)
Para datos casi en tiempo real (últimos 1-10 días) la API requiere un MAP_KEY gratuito:
exportar FIRMS_MAP_KEY en el entorno (no se guarda en el repo) y usar --nrt.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

ID = "nasa_firms"
B = "https://firms.modaps.eosdis.nasa.gov/data/country/{s}/{y}/{s}_{y}_Ecuador.csv"
NRT = "https://firms.modaps.eosdis.nasa.gov/api/country/csv/{k}/{s}/ECU/{d}"
INICIO = {"modis": 2000, "viirs-snpp": 2012, "viirs-noaa20": 2018}


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--sensores", nargs="+", default=["modis", "viirs-snpp"], choices=list(INICIO))
    p.add_argument("--desde", type=int, default=2001)
    p.add_argument("--hasta", type=int, default=2025)
    p.add_argument("--nrt", action="store_true", help="Últimos 10 días vía API (requiere FIRMS_MAP_KEY)")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    hechos = []
    for sen in args.sensores:
        anios = [2023] if args.muestra else range(max(args.desde, INICIO[sen]), args.hasta + 1)
        for y in anios:
            u = B.format(s=sen, y=y)
            hechos.append(descargar(u, args.destino / sen / u.rsplit("/", 1)[-1], s, reintentos=2))
        if args.muestra:
            break
    if args.nrt:
        k = os.environ.get("FIRMS_MAP_KEY")
        if not k:
            log.error("Defina FIRMS_MAP_KEY (https://firms.modaps.eosdis.nasa.gov/api/map_key/)")
        else:
            for sen in ("VIIRS_SNPP_NRT", "MODIS_NRT"):
                r = s.get(NRT.format(k=k, s=sen, d=10), timeout=120)
                (args.destino / "nrt").mkdir(parents=True, exist_ok=True)
                (args.destino / "nrt" / f"{sen}_ultimos10dias.csv").write_bytes(r.content)
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
