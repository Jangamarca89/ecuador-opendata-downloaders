"""INEC: Encuesta de Superficie y Producción Agropecuaria Continua (ESPAC), microdatos.

Por defecto 2020-2025 (2020 contiene uso de agroquímicos/fitosanitarios). Use --desde 2014."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_espac"
SLUGS = ["estadisticas-agropecuarias-2", "encuesta-de-superficie-y-produccion-agropecuaria-continua"]
TOKENS = ["superficie-y-produccion-agropecuaria-continua", "superficie-produccion-agropecuaria-continua"]

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2020, 2025)
