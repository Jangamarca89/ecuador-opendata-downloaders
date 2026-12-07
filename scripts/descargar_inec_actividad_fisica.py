"""INEC: Encuesta de Actividad Física y Sedentarismo 2024 (adicional, enfermedades crónicas), microdatos."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_actividad_fisica"
SLUGS = ["actividad-fisica-y-sedentarismo"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2024, 2026)
