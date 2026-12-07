"""SNGR (ADICIONAL): Eventos peligrosos 2010-2023 (inundaciones, deslizamientos, incendios, etc.) por parroquia y fecha. Nextcloud de gestionderiesgos."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ckan_comun import main_ckan  # noqa: E402

ID = "sngr_eventos_peligrosos"
DATASETS = ["eventos-peligrosos", "eventos-peligrosos-2023"]

if __name__ == "__main__":
    main_ckan(ID, __doc__, DATASETS)
