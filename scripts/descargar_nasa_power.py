"""NASA POWER (ADICIONAL): meteorología diaria por punto (MERRA-2/GEOS), sin clave, 1981-presente.

API pública (verificada 2026-10-20):
  https://power.larc.nasa.gov/api/temporal/daily/point?parameters=...&community=AG
      &longitude=<lon>&latitude=<lat>&start=AAAAMMDD&end=AAAAMMDD&format=CSV&header=false
Resolución nativa 0.5° × 0.625° (gruesa): útil como respaldo rápido de ERA5-Land
para centroides de cantón/parroquia.

Puntos: --puntos CSV con columnas id,lat,lon  o  --shapefile (polígonos; requiere
geopandas) con --campo-id (p. ej. DPA_CANTON) para usar centroides.
Un CSV por punto en Datos_Nuevos/nasa_power/; se salta si ya existe.
"""
import io
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, log, parser_base, sesion  # noqa: E402

ID = "nasa_power"
API = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAM = "T2M,T2M_MAX,T2M_MIN,T2MDEW,RH2M,PRECTOTCORR,WS2M,ALLSKY_SFC_SW_DWN"


def puntos(args) -> pd.DataFrame:
    if args.puntos:
        return pd.read_csv(args.puntos, dtype={"id": str})
    if args.shapefile:
        import geopandas as gpd
        g = gpd.read_file(args.shapefile).to_crs(4326)
        c = g.geometry.representative_point()
        return pd.DataFrame({"id": g[args.campo_id].astype(str), "lat": c.y, "lon": c.x})
    if args.muestra:  # punto de prueba (Quito aprox.)
        return pd.DataFrame({"id": ["prueba_quito"], "lat": [-0.2], "lon": [-78.5]})
    sys.exit("Indique --puntos o --shapefile")


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--puntos", type=Path)
    p.add_argument("--shapefile", type=Path)
    p.add_argument("--campo-id", default="DPA_CANTON")
    p.add_argument("--desde", default="20150101")
    p.add_argument("--hasta", default="20251231")
    p.add_argument("--parametros", default=PARAM)
    args = p.parse_args()
    configurar_log(ID)
    if args.muestra:
        args.desde, args.hasta = "20240101", "20241231"
    s = sesion()
    hechos = []
    for _, r in puntos(args).iterrows():
        ruta = args.destino / f"power_{r['id']}_{args.desde}_{args.hasta}.csv"
        if ruta.exists():
            continue
        q = {"parameters": args.parametros, "community": "AG", "longitude": round(r["lon"], 4),
             "latitude": round(r["lat"], 4), "start": args.desde, "end": args.hasta,
             "format": "CSV", "header": "false"}
        resp = s.get(API, params=q, timeout=(30, 300))
        resp.raise_for_status()
        df = pd.read_csv(io.StringIO(resp.text)).replace(-999.0, pd.NA)
        df.insert(0, "id", r["id"])
        ruta.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(ruta, index=False)
        log.info("%s: %d días", r["id"], len(df))
        hechos.append(ruta)
        time.sleep(1)  # cortesía con la API
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
