"""INEC (ADICIONAL): ENEMDU microdatos – base anual (desde 2025 "enemdu-anual") y cortes de diciembre por año (páginas empleo-diciembre-AAAA).

Inventario: solo tenemos tabulados. Se excluyen matrices de transición (Base_Match)."""
import re  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from inec_comun import EXCLUIR_DEF, main_simple  # noqa: E402,F401

ID = "inec_enemdu"
SLUGS = ["enemdu-anual", "empleo-diciembre"]
TOKENS = []

if __name__ == "__main__":
    main_simple(ID, __doc__, SLUGS, TOKENS, 2018, 2025, re.compile(r"Tabulad|Sintaxis|Formulario|Ficha|Anuario|Bibliotecas|Base_Match|matriz|\.pdf$", re.I))
