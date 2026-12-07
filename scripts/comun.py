"""Utilidades comunes para los descargadores (idempotentes y reanudables)."""
from __future__ import annotations

import argparse
import hashlib
import logging
import os
import sys
import time
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) ecuador-opendata-downloaders/0.1"
TIMEOUT = (30, 300)

log = logging.getLogger("descarga")


def configurar_log(nombre: str) -> None:
    (RAIZ / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(RAIZ / "logs" / f"{nombre}.log", encoding="utf-8"),
        ],
    )


def parser_base(id_fuente: str, descripcion: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=descripcion)
    p.add_argument("--destino", type=Path, default=RAIZ / "Datos_Nuevos" / id_fuente)
    p.add_argument("--muestra", action="store_true",
                   help="Descarga mínima de prueba y copia a muestras/<id>/ si pesa < 5 MB")
    return p


def sesion() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = UA
    # Algunos servidores (INEC) recomprimen con gzip si se acepta; eso rompe tamaños y Range
    s.headers["Accept-Encoding"] = "identity"
    return s


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def descargar(url: str, ruta: Path, s: requests.Session | None = None,
              checksum: str | None = None, algoritmo: str = "sha256",
              reintentos: int = 4, params: dict | None = None,
              tam_minimo: int = 1) -> Path | None:
    """Descarga reanudable. Salta si el archivo existe con el tamaño remoto.

    Devuelve la ruta, o None si falló tras los reintentos.
    """
    s = s or sesion()
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    parcial = ruta.with_suffix(ruta.suffix + ".part")
    for intento in range(reintentos):
        try:
            remoto = None
            try:
                h = s.head(url, params=params, timeout=TIMEOUT[0], allow_redirects=True)
                if h.ok and h.headers.get("Content-Length"):
                    remoto = int(h.headers["Content-Length"])
            except requests.RequestException:
                pass
            if ruta.exists() and ruta.stat().st_size >= tam_minimo and (
                    remoto is None or ruta.stat().st_size == remoto):
                log.info("ya existe, se salta: %s", ruta)
                return ruta
            headers = {}
            modo = "wb"
            if parcial.exists() and remoto and parcial.stat().st_size < remoto:
                headers["Range"] = f"bytes={parcial.stat().st_size}-"
                modo = "ab"
            with s.get(url, params=params, headers=headers, stream=True,
                       timeout=TIMEOUT, allow_redirects=True) as r:
                if r.status_code == 416:
                    parcial.rename(ruta)
                    return ruta
                r.raise_for_status()
                if modo == "ab" and r.status_code != 206:
                    modo = "wb"
                with open(parcial, modo) as f:
                    for b in r.iter_content(1 << 20):
                        f.write(b)
            tam = parcial.stat().st_size
            if remoto and tam != remoto:
                raise IOError(f"tamaño {tam} != remoto {remoto}")
            if tam < tam_minimo:
                raise IOError(f"archivo demasiado pequeño ({tam} B)")
            if checksum:
                h = hashlib.new(algoritmo)
                with open(parcial, "rb") as f:
                    for b in iter(lambda: f.read(1 << 20), b""):
                        h.update(b)
                if h.hexdigest().lower() != checksum.lower():
                    parcial.unlink()
                    raise IOError("checksum no coincide")
            os.replace(parcial, ruta)
            log.info("ok %s (%.2f MB)", ruta, tam / 1e6)
            return ruta
        except requests.HTTPError as e:
            cod = e.response.status_code if e.response is not None else None
            if cod in (401, 403, 404, 410):
                log.error("HTTP %s (sin reintento; ¿geobloqueo? -> descargar_desde_mac): %s", cod, url)
                return None
            espera = 2 ** (intento + 1)
            log.warning("fallo %s (intento %d): %s; reintento en %ds", url, intento + 1, e, espera)
            time.sleep(espera)
        except Exception as e:  # noqa: BLE001
            espera = 2 ** (intento + 1)
            log.warning("fallo %s (intento %d): %s; reintento en %ds", url, intento + 1, e, espera)
            time.sleep(espera)
    log.error("NO se pudo descargar %s", url)
    return None


def copiar_muestra(id_fuente: str, archivos: list[Path], limite_mb: float = 5.0) -> None:
    """Copia archivos pequeños a muestras/<id>/ (máx. 5 MB en total)."""
    import shutil
    dest = RAIZ / "muestras" / id_fuente
    total = 0
    for a in archivos:
        if a is None or not Path(a).exists():
            continue
        tam = Path(a).stat().st_size
        if total + tam > limite_mb * 1e6:
            log.info("muestra omitida por tamaño: %s (%.1f MB)", a, tam / 1e6)
            continue
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(a, dest / Path(a).name)
        total += tam
