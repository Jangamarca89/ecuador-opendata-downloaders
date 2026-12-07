"""CHIRPS v2.0 (UCSB-CHC): precipitación diaria o mensual 0.05°, recortada a Ecuador.

Fuente (verificada 2026-10-20): https://data.chc.ucsb.edu/products/CHIRPS-2.0/
  global_daily/tifs/p05/<AAAA>/chirps-v2.0.<AAAA>.<MM>.<DD>.tif.gz
  global_monthly/tifs/chirps-v2.0.<AAAA>.<MM>.tif.gz   (≈14,6 MB c/u; hasta 2026-09)
No hay recorte oficial para Ecuador: se baja el global y, si rasterio está instalado
(pip install rasterio), se recorta al recuadro de Ecuador y se borra el global
(--conservar-global para mantenerlo).
"""
import gzip
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log, descargar, log, parser_base, sesion  # noqa: E402

ID = "chirps"
B = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/"
BBOX = (-92.2, -5.1, -75.1, 2.0)  # oeste, sur, este, norte


def recortar(tif_gz: Path, conservar: bool) -> Path | None:
    try:
        import rasterio
        from rasterio.windows import from_bounds
    except ImportError:
        log.warning("rasterio no instalado: se conserva el global %s", tif_gz.name)
        return tif_gz
    sal = tif_gz.with_name(tif_gz.name.replace(".tif.gz", "_ECU.tif"))
    if sal.exists():
        return sal
    tif = tif_gz.with_suffix("")
    with gzip.open(tif_gz) as fi, open(tif, "wb") as fo:
        shutil.copyfileobj(fi, fo)
    with rasterio.open(tif) as src:
        w = from_bounds(*BBOX, transform=src.transform)
        datos = src.read(1, window=w)
        perfil = src.profile | {"height": datos.shape[0], "width": datos.shape[1],
                                "transform": src.window_transform(w), "compress": "lzw"}
        with rasterio.open(sal, "w", **perfil) as dst:
            dst.write(datos, 1)
    tif.unlink()
    if not conservar:
        tif_gz.unlink()
    return sal


def main():
    p = parser_base(ID, __doc__)
    p.add_argument("--escala", choices=["mensual", "diaria"], default="mensual")
    p.add_argument("--desde", type=int, default=2015)
    p.add_argument("--hasta", type=int, default=2026)
    p.add_argument("--conservar-global", action="store_true")
    args = p.parse_args()
    configurar_log(ID)
    s = sesion()
    import datetime as dt
    for y in range(args.desde, args.hasta + 1):
        for m in range(1, 13):
            if args.escala == "mensual":
                urls = [f"{B}global_monthly/tifs/chirps-v2.0.{y}.{m:02d}.tif.gz"]
            else:
                ult = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)).day
                urls = [f"{B}global_daily/tifs/p05/{y}/chirps-v2.0.{y}.{m:02d}.{d:02d}.tif.gz" for d in range(1, ult + 1)]
            for u in urls:
                ruta = args.destino / args.escala / str(y) / u.rsplit("/", 1)[-1]
                if ruta.with_name(ruta.name.replace(".tif.gz", "_ECU.tif")).exists():
                    continue
                r = descargar(u, ruta, s, reintentos=2)
                if r:
                    recortar(r, args.conservar_global)


if __name__ == "__main__":
    main()
