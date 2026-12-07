"""INEC (ADICIONAL): Encuesta Nacional sobre Desnutrición Infantil (ENDI) ronda 1 (2022-2023) y Galápagos, microdatos STATA/RDS.

Inventario: solo tabulados ronda 1-2 y DCI cantonal. Si INEC publica la ronda 2 en una
página enlazada desde la principal, el rastreo la detecta."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_endi"
SLUGS = ["encuesta-nacional-de-desnutricion-1-ronda", "encuesta-nacional-sobre-desnutricion-infantil"]
TOKENS = ["desnutricion"]

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2022, 2025)
