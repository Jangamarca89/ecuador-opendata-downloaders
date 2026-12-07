"""Descargador genérico para cualquier conjunto de datosabiertos.gob.ec (CKAN).

Uso: python3 scripts/descargar_ckan_dataset.py --dataset <name> [--dataset <name2> ...]
El nombre (slug) de cada conjunto sale de su URL en datosabiertos.gob.ec o del catálogo que
genera scripts/catalogo_ckan.py. Requiere IP de Ecuador para los recursos alojados allí.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ckan_comun import ejecutar  # noqa: E402
from comun import RAIZ, configurar_log  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset", action="append", default=[])
    p.add_argument("--destino", type=Path, default=RAIZ / "Datos_Nuevos" / "ckan_otros")
    p.add_argument("--desde", type=int, default=None)
    p.add_argument("--hasta", type=int, default=None)
    p.add_argument("--muestra", action="store_true")
    p.add_argument("--solo-listar", action="store_true")
    args = p.parse_args()
    configurar_log("ckan_otros")
    ds = list(args.dataset)
    if not ds:
        sys.exit("Indique al menos un --dataset")
    for d in ds:
        try:
            ejecutar("ckan_otros", [d], args)
        except Exception as e:  # noqa: BLE001
            print(f"ERROR {d}: {e}", file=sys.stderr)
