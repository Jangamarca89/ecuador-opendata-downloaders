"""INEC: Encuesta de Condiciones de Vida ECV 2013-2014 (6.ª ronda), microdatos.

La 6.ª ronda (2013-2014) está en documentos/web-inec/ECV/ECV_2015/. Rondas previas
(1995, 1998, 1999, 2006) se obtienen con --desde 1995."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_ecv"
SLUGS = ["documentos/web-inec/ECV/ECV_2015", "encuesta-de-condiciones-de-vida-ecv"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2014, 2015)
