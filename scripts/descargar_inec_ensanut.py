"""INEC: ENSANUT 2012 y 2018 (incluye base ajustada 2018 de personas), microdatos.

Nota: ENSANUT 2012 se publica sin año en el nombre del archivo; se guarda en sin_anio/."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_ensanut"
SLUGS = ["encuesta-nacional-de-salud-salud-reproductiva-y-nutricion-ensanut-2012", "salud-salud-reproductiva-y-nutricion", "ensanut-ajustada-2018"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2012, 2018, re.compile(r"Tabulad|Indicadores|Sintaxis|Formulario|Manual|Ficha|Bibliotecas|\.pdf$", re.I))
