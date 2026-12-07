"""MapBiomas Ecuador: cobertura y uso del suelo anual 1985-2024 (Colección 3), 30 m.

Bucket público de Google Cloud (verificado 2026-10-20, listado anónimo por la API JSON):
  gs://mapbiomas-public/initiatives/ecuador/collection_3/coverage/ecuador_coverage_<AAAA>.tif
  (40 archivos 1985-2024; ≈34 MB c/u) + collection_3/atbd y collection_3/download.
Otras carpetas: transitions/, water/, collection_2/ (1985-2023). Leyenda en collection_2/legend/.
Uso: --coleccion collection_3 --capa coverage --desde 2000 --hasta 2024
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, descargar, log, parser_base, sesion  # noqa: E402

ID = "mapbiomas_ecuador"
API = "https://storage.googleapis.com/storage/v1/b/mapbiomas-public/o"
PUB = "https://storage.googleapis.com/mapbiomas-public/"


def listar(s, prefijo):
    items, token = [], None
    while True:
        params = {"prefix": prefijo, "maxResults": 1000, "fields": "items(name,size,md5Hash),nextPageToken"}
        if token:
            params["pageToken"] = token
        j = s.get(API, params=params, timeout=60).json()
        items += j.get("items", [])
        token = j.get("nextPageToken")
        if not token:
            return items


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--coleccion", default="collection_3")
    p.add_argument("--capa", default="coverage")
    p.add_argument("--desde", type=int, default=1985)
    p.add_argument("--hasta", type=int, default=2024)
    p.add_argument("--solo-listar", action="store_true")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    items = listar(s, f"initiatives/ecuador/{args.coleccion}/{args.capa}/")
    sel = []
    for it in items:
        m = re.search(r"(19|20)\d\d", it["name"].rsplit("/", 1)[-1])
        if it["name"].endswith(".tif") and (not m or args.desde <= int(m.group(0)) <= args.hasta):
            sel.append(it)
    log.info("%d archivos (%.0f MB)", len(sel), sum(int(i["size"]) for i in sel) / 1e6)
    if args.solo_listar:
        for i in sel:
            print(i["name"], i["size"])
        return
    import base64
    for i in sel:
        md5 = base64.b64decode(i["md5Hash"]).hex() if i.get("md5Hash") else None
        descargar(PUB + i["name"], args.destino / i["name"].rsplit("/", 1)[-1], s,
                  checksum=md5, algoritmo="md5")


if __name__ == "__main__":
    main()
