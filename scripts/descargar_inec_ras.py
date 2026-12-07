"""INEC: Registro Estadístico de Recursos y Actividades de Salud (RAS), microdatos.

Rastrea la página vigente (RAS 2021), las páginas anuales y la información histórica.
Por defecto 2018-2024 (si INEC publica años posteriores a 2021 se detectan solos).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import configurar_log  # noqa: E402
from inec_comun import PATRON_DATOS, ejecutar, parser_inec  # noqa: E402

ID = "inec_ras"
SLUGS = ["actividades-y-recursos-de-salud", "recursos-y-actividades-de-salud",
         "recursos-y-actividades-de-salud-informacion-historica",
         "actividades-y-recursos-de-salud-bases-de-datos", "actividades-recursos-salud"]
TOKENS = ["recursos-de-salud", "recursos-y-actividades", "recursos-salud"]
EXCLUIR = re.compile(r"Tabulad|SINTAXIS|FICHAS|FORMULARIO|Anuario|\.pdf$", re.I)

if __name__ == "__main__":
    args = parser_inec(ID, __doc__, 2018, 2024).parse_args()
    configurar_log(ID)
    ejecutar(ID, SLUGS, TOKENS, args, PATRON_DATOS, EXCLUIR)
