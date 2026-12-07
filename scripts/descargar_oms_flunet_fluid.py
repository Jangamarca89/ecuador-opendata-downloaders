"""OMS: FluNet (virología) y FluID (epidemiología ILI/SARI/IRAG) para Ecuador.

API pública OData de xMart (sin cuenta):
  https://xmart-api-public.who.int/FLUMART/VIW_FNT      (FluNet)
  https://xmart-api-public.who.int/FLUMART/VIW_FID_EPI  (FluID por grupo de edad)
La vista VIW_FID responde 403 NOT_ALLOWED; usar VIW_FID_EPI.
Descarga completa del país (no hay incremental fiable), se sobrescribe si cambia.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, log, parser_base, sesion  # noqa: E402

ID = "oms_flunet_fluid"
API = "https://xmart-api-public.who.int/FLUMART/"
VISTAS = {"flunet": "VIW_FNT", "fluid": "VIW_FID_EPI"}


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--pais", default="ECU", help="ISO3 (por defecto ECU)")
    p.add_argument("--desde", type=int, default=None, help="ISO_YEAR inicial")
    p.add_argument("--hasta", type=int, default=None, help="ISO_YEAR final")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    args.destino.mkdir(parents=True, exist_ok=True)
    hechos = []
    for nombre, vista in VISTAS.items():
        filtro = f"COUNTRY_CODE eq '{args.pais}'"
        if args.desde:
            filtro += f" and ISO_YEAR ge {args.desde}"
        if args.hasta:
            filtro += f" and ISO_YEAR le {args.hasta}"
        r = s.get(API + vista, params={"$format": "csv", "$filter": filtro}, timeout=(30, 600))
        r.raise_for_status()
        ruta = args.destino / f"{nombre}_{args.pais}.csv"
        ruta.write_bytes(r.content)
        df = pd.read_csv(ruta, low_memory=False)
        log.info("%s: %d filas, %s a %s", nombre, len(df), df["ISO_WEEKSTARTDATE"].min(),
                 df["ISO_WEEKSTARTDATE"].max())
        df.to_parquet(ruta.with_suffix(".parquet"), index=False)
        hechos.append(ruta)
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
