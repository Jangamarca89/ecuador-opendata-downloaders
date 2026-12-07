"""Recorre TODO el catálogo CKAN de datosabiertos.gob.ec y filtra lo útil para el proyecto.

Fuente primaria: https://datosabiertos.gob.ec/api/3/action/package_search
Respaldo (si la primaria bloquea, p. ej. desde la nube): el espejo público de
AmeriGEOSS https://data.amerigeoss.org (organización `ec`, cosecha "Ecuador {CKAN}").
El espejo solo replica METADATOS: las URLs de recursos siguen apuntando a
datosabiertos.gob.ec, así que la descarga real debe hacerse desde una IP de Ecuador.

Salidas en catalogo_ckan/:
  ckan_paquetes.csv  – un registro por conjunto de datos
  ckan_recursos.csv  – un registro por recurso (archivo)
  ckan_filtrado.csv  – conjuntos con temática relevante y su categoría
"""
import argparse
import re
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun import RAIZ, configurar_log, log, sesion  # noqa: E402

PRIMARIA = "https://datosabiertos.gob.ec/api/3/action/package_search"
ESPEJO = "https://data.amerigeoss.org/api/3/action/package_search"

TEMAS = {
    "salud": r"salud|hospital|egreso|morbilid|mortalid|defunci|nacid|vacun|enfermed|dengue|malaria|"
             r"epidemi|vih|tuberculos|medicament|farmac|msp|iess|discapacid|nutrici|desnutri|embaraz|"
             r"materna|suicid|covid|sanitari|arcsa|establecimientos? de salud|camas",
    "clima_ambiente": r"clima|precipit|temperatura|lluvia|meteorol|inamhi|aire|contamina|pm2|pm10|"
                      r"emision|incendio|foco|calor|forestal|deforest|ambient|agua|hidrolog|caudal|"
                      r"sequ[ií]a|inundac|riesgo|amenaza|volc|sism|desastre|eventos? peligros",
    "violencia": r"homicid|delito|violenc|femicid|desaparec|detenid|robo|crimen|seguridad|polic|"
                 r"emergencia|ecu.?911|incidente|muertes? violent|sicariato|armas|penitenci|"
                 r"medicina legal|pericia|siniestr|accidente|tr[aá]nsito",
    "socioeconomia": r"pobreza|bono|registro social|mies|desarrollo humano|empleo|desempleo|ingreso|"
                     r"educaci|escolar|vivienda|poblaci|censo|migraci|movilidad humana|nbi|"
                     r"desigualdad|protecci[oó]n social|transferencia|cdh|inclusi",
    "movilidad_transporte": r"movilidad|transporte|vial|matricul|veh[ií]culo|aeropuert|terminal|"
                            r"pasajer|tr[aá]fico",
    "compras_insumos": r"compras p[uú]blicas|sercop|contrataci|ocds|insumo",
}


def paginar(url: str, s, filas: int = 500, fq: str | None = None):
    inicio, total = 0, None
    while total is None or inicio < total:
        params = {"rows": filas, "start": inicio, "sort": "name asc"}
        if fq:
            params["fq"] = fq
        r = s.get(url, params=params, timeout=(30, 300))
        r.raise_for_status()
        res = r.json()["result"]
        total = res["count"]
        yield from res["results"]
        inicio += filas
        log.info("CKAN %s: %d/%d", url.split("/")[2], min(inicio, total), total)
        time.sleep(0.5)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--destino", type=Path, default=RAIZ / "catalogo_ckan")
    p.add_argument("--fuente", choices=["auto", "primaria", "espejo"], default="auto")
    args = p.parse_args()
    configurar_log("catalogo_ckan")
    s = sesion()
    origen = None
    if args.fuente in ("auto", "primaria"):
        try:
            r = s.get(PRIMARIA, params={"rows": 0}, timeout=40)
            if r.ok and r.json().get("success"):
                origen = ("primaria", PRIMARIA, None)
        except Exception as e:  # noqa: BLE001
            log.warning("primaria no responde: %s", e)
        if origen is None and args.fuente == "primaria":
            sys.exit("datosabiertos.gob.ec no responde (¿geobloqueo?)")
    if origen is None:
        origen = ("espejo_amerigeoss", ESPEJO, "organization:ec")
    log.info("usando %s", origen[0])
    paquetes, recursos = [], []
    for d in paginar(origen[1], s, fq=origen[2]):
        org = (d.get("organization") or {}).get("title", "")
        extras = {e["key"]: e["value"] for e in d.get("extras", [])}
        tags = ", ".join(t["name"] for t in d.get("tags", []))
        texto = " ".join([d.get("title", ""), d.get("notes") or "", tags, org,
                          extras.get("publisher_name", "")]).lower()
        temas = [k for k, rx in TEMAS.items() if re.search(rx, texto)]
        paquetes.append({
            "name": d["name"], "title": d.get("title"), "organizacion": org,
            "publicador": extras.get("publisher_name", d.get("author") or ""),
            "licencia": d.get("license_title"), "modificado": d.get("metadata_modified"),
            "n_recursos": len(d.get("resources", [])), "tags": tags,
            "formatos": ", ".join(sorted({(r.get("format") or "").upper() for r in d.get("resources", [])})),
            "temas": ";".join(temas), "origen": origen[0],
            "url": f"https://datosabiertos.gob.ec/dataset/{d['name']}",
            "notas": (d.get("notes") or "").replace("\n", " ")[:400],
        })
        for r in d.get("resources", []):
            recursos.append({"dataset": d["name"], "recurso": r.get("name"), "formato": r.get("format"),
                             "url": r.get("url"), "tamano_bytes": r.get("size"),
                             "creado": r.get("created"), "modificado": r.get("last_modified")})
    args.destino.mkdir(parents=True, exist_ok=True)
    dp = pd.DataFrame(paquetes)
    dp.to_csv(args.destino / "ckan_paquetes.csv", index=False)
    pd.DataFrame(recursos).to_csv(args.destino / "ckan_recursos.csv", index=False)
    filt = dp[dp["temas"] != ""].copy()
    filt.to_csv(args.destino / "ckan_filtrado.csv", index=False)
    log.info("paquetes=%d recursos=%d filtrados=%d", len(dp), len(recursos), len(filt))
    print(filt["temas"].str.split(";").explode().value_counts().to_string())


if __name__ == "__main__":
    main()
