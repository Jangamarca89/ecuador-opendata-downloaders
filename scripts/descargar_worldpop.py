"""WorldPop: población por grilla de Ecuador (GeoTIFF).

API REST pública (verificada 2026-10-20): https://hub.worldpop.org/rest/data/pop/<alias>?iso3=ECU
Alias útiles:
  G2_CN_POP_R25A_1km   2015-2030, 1 km, restringida a asentamientos, ajustada a ONU (R2025A)  [defecto]
  G2_CN_POP_R25A_100m  2015-2030, 100 m (R2025A)
  wpgp                 2000-2020, 100 m sin restricción (serie histórica)
  wpic1km              2000-2020, 1 km sin restricción
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, copiar_muestra, descargar, log, parser_base, sesion  # noqa: E402

ID = "worldpop"
API = "https://hub.worldpop.org/rest/data/pop/"


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--alias", default="G2_CN_POP_R25A_1km")
    p.add_argument("--desde", type=int, default=2015)
    p.add_argument("--hasta", type=int, default=2030)
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    datos = s.get(API + args.alias, params={"iso3": "ECU"}, timeout=60).json()["data"]
    log.info("%s: %d años disponibles", args.alias, len(datos))
    hechos = []
    for d in sorted(datos, key=lambda x: x["popyear"]):
        y = int(d["popyear"])
        if not (args.desde <= y <= args.hasta) or (args.muestra and hechos):
            continue
        for u in d["files"]:
            hechos.append(descargar(u, args.destino / args.alias / u.rsplit("/", 1)[-1], s))
    if args.muestra:
        copiar_muestra(ID, hechos)


if __name__ == "__main__":
    main()
