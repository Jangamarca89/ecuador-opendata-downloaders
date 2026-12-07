"""INEC: Encuesta Nacional sobre Relaciones Familiares y Violencia de Género contra las Mujeres (ENVIGMU) 2019, microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_envigmu"
SLUGS = ["violencia-de-genero"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2011, 2019)
