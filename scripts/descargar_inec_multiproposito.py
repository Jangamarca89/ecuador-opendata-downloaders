"""INEC: Encuesta Nacional Multipropósito de Hogares 2018-2020 (incluye sección de salud), microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_multiproposito"
SLUGS = ["encuesta-nacional-multiproposito-de-hogares", "encuesta-nacional-multiproposito-de-hogares-2018", "encuesta-nacional-multiproposito-de-hogares-2019"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2018, 2020)
