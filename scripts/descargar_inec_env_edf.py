"""INEC: Nacidos Vivos y Defunciones Fetales (ENV/EDF), microdatos 2007-2024.

Excluye defunciones generales (EDG), que ya tenemos, y tabulados/anuarios.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log  # noqa: E402
from inec_comun import PATRON_DATOS, ejecutar, parser_inec  # noqa: E402

ID = "inec_env_edf"
SLUGS = ["nacidos-vivos-y-defunciones-fetales", "nacimientos-y-defunciones-informacion-historica",
         "nacimientos-bases-de-datos", "defunciones-generales-y-fetales-bases-de-datos"]
TOKENS = ["nacimientos", "nacidos-vivos", "defunciones-fetales", "generales-y-fetales"]
EXCLUIR = re.compile(r"def_generales|EDG|defunciones_generales|Tabulad|Anuario|Sintaxis|MAPAS|"
                     r"Defunciones_generales|\.pdf$", re.I)

if __name__ == "__main__":
    args = parser_inec(ID, __doc__, 2007, 2024).parse_args()
    configurar_log(ID)
    ejecutar(ID, SLUGS, TOKENS, args, PATRON_DATOS, EXCLUIR)
