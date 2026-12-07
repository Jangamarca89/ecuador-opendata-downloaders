"""INEC: Censo Penitenciario 2022 (adicional, violencia/justicia), microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_censo_penitenciario"
SLUGS = ["censo-penitenciario-2022"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2022, 2023)
