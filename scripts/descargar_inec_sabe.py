"""INEC: Encuesta de Salud, Bienestar y Envejecimiento SABE I-II 2009 (adicional, adulto mayor), microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_sabe"
SLUGS = ["encuesta-de-salud-bienestar-del-adulto-mayor"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2009, 2009, patron=re.compile(r"\.zip$", re.I))
