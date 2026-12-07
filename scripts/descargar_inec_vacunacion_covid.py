"""INEC: Encuesta de vacunación COVID-19 2021 IV trimestre (adicional), microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_vacunacion_covid"
SLUGS = ["vacunacion-covid-19"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2021, 2022)
