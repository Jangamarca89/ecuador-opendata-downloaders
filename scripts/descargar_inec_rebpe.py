"""INEC: Registro Estadístico Base de Población del Ecuador (REBPE) 2023 (adicional, denominadores)."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_rebpe"
SLUGS = ["registro-estadistico-base-de-poblacion-del-ecuador"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2022, 2026)
