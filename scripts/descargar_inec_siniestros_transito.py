"""INEC: Siniestros de tránsito (anual y trimestral) y Estadística de Transporte ESTRA/ANET (vehículos matriculados), microdatos 2018-2026."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_siniestros_transito"
SLUGS = ["transporte", "estadisticas-siniestros-de-transito", "siniestros-transito-trimestral", "informacion-de-anos-anteriores-transporte", "estadisticas-transporte", "estadisticas-de-transporte", "informacion-historica-siniestros-transito-trimestral"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2018, 2026)
