# ecuador-opendata-downloaders

Descargadores en Python para datos abiertos de Ecuador y series de contexto (clima, población, dengue, influenza) útiles en epidemiología y salud pública. **Este repositorio no contiene datos**: solo código que baja los archivos desde sus fuentes oficiales.

*Python downloaders for Ecuadorian open data and context series (climate, population, dengue, influenza) used in epidemiology and public health. This repository ships code only, no data.*

## Qué hace

- Un script por fuente (`scripts/descargar_<fuente>.py`), con la misma interfaz: `--destino`, `--muestra` (descarga mínima de prueba) y, cuando aplica, `--desde/--hasta`. Los del INEC aceptan además `--solo-listar` y `--formato spss|csv|todos`.
- Idempotentes: saltan lo ya descargado si el tamaño remoto coincide, reanudan descargas parciales (`.part` con HTTP Range) y verifican el checksum cuando la fuente lo publica.
- Registro de cada corrida en `logs/`. Lo descargado va a `Datos_Nuevos/<fuente>/` (ignorado por git).

## Uso

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/descargar_noaa_oni.py            # Índice Oceánico El Niño
.venv/bin/python scripts/descargar_opendengue.py          # dengue, Ecuador nacional y provincial
.venv/bin/python scripts/descargar_inec_env_edf.py --solo-listar
.venv/bin/python scripts/descargar_ckan_dataset.py --dataset <slug-de-datosabiertos.gob.ec>
```

`python3 scripts/descargar_<fuente>.py --help` muestra las opciones de cada uno.

## Fuentes incluidas

| Script | Fuente |
|---|---|
| `descargar_chirps.py` | CHIRPS v2.0 (UCSB-CHC): precipitación diaria o mensual 0.05°, recortada a Ecuador. |
| `descargar_ckan_dataset.py` | Descargador genérico para cualquier conjunto de datosabiertos.gob.ec (CKAN). |
| `descargar_inec_actividad_fisica.py` | INEC: Encuesta de Actividad Física y Sedentarismo 2024 (enfermedades crónicas), microdatos. |
| `descargar_inec_camas.py` | INEC: Estadística de Camas y Egresos Hospitalarios (ECEH) – bases de CAMAS 2007-2024. |
| `descargar_inec_censo2022.py` | INEC: Censo de Población y Vivienda 2022 – microdatos (vivienda, hogar, población, |
| `descargar_inec_censo_penitenciario.py` | INEC: Censo Penitenciario 2022 (violencia/justicia), microdatos. |
| `descargar_inec_ecv.py` | INEC: Encuesta de Condiciones de Vida ECV 2013-2014 (6.ª ronda), microdatos. |
| `descargar_inec_endi.py` | INEC: Encuesta Nacional sobre Desnutrición Infantil (ENDI) ronda 1 (2022-2023) y Galápagos, microd |
| `descargar_inec_enemdu.py` | INEC: ENEMDU microdatos – base anual (desde 2025 "enemdu-anual") y cortes de diciembre por año (pá |
| `descargar_inec_ensanut.py` | INEC: ENSANUT 2012 y 2018 (incluye base ajustada 2018 de personas), microdatos. |
| `descargar_inec_env_edf.py` | INEC: Nacidos Vivos y Defunciones Fetales (ENV/EDF), microdatos 2007-2024. |
| `descargar_inec_envigmu.py` | INEC: Encuesta Nacional sobre Relaciones Familiares y Violencia de Género contra las Mujeres (ENVIGMU) 2019, m |
| `descargar_inec_espac.py` | INEC: Encuesta de Superficie y Producción Agropecuaria Continua (ESPAC), microdatos. |
| `descargar_inec_multiproposito.py` | INEC: Encuesta Nacional Multipropósito de Hogares 2018-2020 (incluye sección de salud), microdatos. |
| `descargar_inec_ras.py` | INEC: Registro Estadístico de Recursos y Actividades de Salud (RAS), microdatos. |
| `descargar_inec_rebpe.py` | INEC: Registro Estadístico Base de Población del Ecuador (REBPE) 2023 (denominadores). |
| `descargar_inec_sabe.py` | INEC: Encuesta de Salud, Bienestar y Envejecimiento SABE I-II 2009 (adulto mayor), microdatos. |
| `descargar_inec_siniestros_transito.py` | INEC: Siniestros de tránsito (anual y trimestral) y Estadística de Transporte ESTRA/ANET (vehículos matriculad |
| `descargar_inec_vacunacion_covid.py` | INEC: Encuesta de vacunación COVID-19 2021 IV trimestre (adicional), microdatos. |
| `descargar_mapbiomas_ecuador.py` | MapBiomas Ecuador: cobertura y uso del suelo anual 1985-2024 (Colección 3), 30 m. |
| `descargar_nasa_firms.py` | NASA FIRMS: focos de fuego activos de Ecuador (MODIS 1 km, VIIRS 375 m). |
| `descargar_nasa_power.py` | NASA POWER: meteorología diaria por punto (MERRA-2/GEOS), sin clave, 1981-presente. |
| `descargar_noaa_oni.py` | NOAA CPC: Índice Oceánico El Niño (ONI, ERSSTv5) y Niño 1+2 (costa de Ecuador/Perú). |
| `descargar_oms_flunet_fluid.py` | OMS: FluNet (virología) y FluID (epidemiología ILI/SARI/IRAG) para Ecuador. |
| `descargar_opendengue.py` | OpenDengue (CC BY 4.0): casos de dengue de Ecuador nacional y provincial (Admin1). |
| `descargar_sercop_ocds.py` | SERCOP: Contrataciones Abiertas Ecuador (OCDS) – descarga masiva + filtro salud. |
| `descargar_sngr_eventos_peligrosos.py` | SNGR: Eventos peligrosos 2010-2023 (inundaciones, deslizamientos, incendios, etc.) por parroquia y |
| `descargar_worldpop.py` | WorldPop: población por grilla de Ecuador (GeoTIFF). |

`scripts/catalogo_ckan.py` recorre el CKAN de datosabiertos.gob.ec y arma un listado de sus conjuntos.

## Importante

- **Los datos pertenecen a sus fuentes** (INEC, SERCOP, SNGR, OMS, NASA, NOAA, UCSB-CHC, WorldPop, MapBiomas, OpenDengue y otras) y cada una tiene sus propias condiciones de uso y citación. Léalas antes de reutilizar o redistribuir.
- Los microdatos del INEC son de acceso abierto, pero no permiten identificar a nadie ni inferir causalidad individual. Use solo agregados al publicar y respete las leyes de protección de datos personales aplicables.
- Algunos portales (por ejemplo datosabiertos.gob.ec) responden solo a IP de Ecuador o bloquean servidores en la nube.
- Los portales cambian sus URL con frecuencia. Si un script falla, abra un *issue* con el mensaje de error.
- Este proyecto es independiente y no está afiliado a ninguna de las instituciones citadas. No se ofrece garantía alguna (ver `LICENSE`).

## Pruebas

```bash
.venv/bin/pip install pytest && .venv/bin/python -m pytest -q tests
```

Las pruebas no usan red: comprueban que cada script se importa y muestra su ayuda.

## Contribuir

Se agradecen nuevos descargadores de fuentes abiertas, correcciones de URL y mejoras a la documentación. Cada fuente nueva debe seguir la interfaz común de `scripts/comun.py`.

## Licencia

MIT. Ver `LICENSE`.

---

## English summary

Python scripts that download Ecuadorian open data (INEC surveys and health registries, SERCOP open contracting, SNGR hazard events) and context series (CHIRPS rainfall, NASA POWER and FIRMS, NOAA ONI, WorldPop, MapBiomas, OpenDengue, WHO FluNet/FluID). One script per source with a common CLI (`--destino`, `--muestra`, `--desde/--hasta`), resumable and idempotent downloads, and per-run logs. No data is included: each dataset remains under its source's terms. Some Ecuadorian portals only answer from Ecuadorian IP addresses. MIT licensed; contributions welcome.
