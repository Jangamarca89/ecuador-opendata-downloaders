"""Pruebas sin red: los scripts se importan y muestran su ayuda."""
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = sorted((RAIZ / "scripts").glob("descargar_*.py"))


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_ayuda(script):
    r = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-400:]
    assert "usage" in r.stdout.lower()


def test_agente_de_usuario():
    sys.path.insert(0, str(RAIZ / "scripts"))
    import comun

    assert "ecuador-opendata-downloaders" in comun.UA
