"""INEC: Estadística de Camas y Egresos Hospitalarios (ECEH) – bases de CAMAS 2007-2024.

Las bases de egresos ya las tenemos (2007-2024); a partir de 2020 el INEC publica
camas y egresos en el mismo paquete, por lo que el zip incluye ambas.
Se excluyen los zips de solo egresos (2007-2017).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log  # noqa: E402
from inec_comun import PATRON_DATOS, ejecutar, parser_inec  # noqa: E402

ID = "inec_camas"
SLUGS = ["camas-y-egresos-hospitalarios", "camas-y-egresos-hospitalarios-informacion-historica"]
TOKENS = ["camas-y-egresos-hospitalarios"]
EXCLUIR = re.compile(r"Tabulad|Sintaxis|Formulario|Ficha|\.pdf$|bdd_egresos?_hos", re.I)

if __name__ == "__main__":
    args = parser_inec(ID, __doc__, 2007, 2024).parse_args()
    configurar_log(ID)
    ejecutar(ID, SLUGS, TOKENS, args, PATRON_DATOS, EXCLUIR)
