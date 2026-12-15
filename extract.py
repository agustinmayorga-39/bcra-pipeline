import logging  # ⭐
import os
import time  # ⭐

import pandas as pd
import requests

# ⭐ Configuración del logging: cada mensaje sale con fecha, hora y nivel
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

SERIES = {
    1: {"nombre": "reservas_internacionales", "unidad": "millones de USD"},
    5: {"nombre": "dolar_mayorista", "unidad": "pesos por dólar"},
    7: {"nombre": "tasa_badlar", "unidad": "% anual (TNA)"},
    27: {"nombre": "inflacion_mensual", "unidad": "% mensual"},
}
DESDE = "2024-01-01"
HASTA = "2026-11-30"
INTENTOS = 3  # ⭐
ESPERA_SEGUNDOS = 5  # ⭐


def bajar_serie(id_variable: int, desde: str, hasta: str) -> pd.DataFrame:
    """Baja una serie de la API del BCRA. Reintenta si la conexión falla."""
    url = f"https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{id_variable}"
    params = {"desde": desde, "hasta": hasta, "limit": 3000}

    # ⭐ Hasta 3 intentos
    for intento in range(1, INTENTOS + 1):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return pd.DataFrame(r.json()["results"][0]["detalle"])
        except requests.exceptions.RequestException as error:
            logging.warning(f"Variable {id_variable}: falló el intento {intento} de {INTENTOS} ({error})")
            if intento == INTENTOS:
                raise
            time.sleep(ESPERA_SEGUNDOS)


tablas = []
for id_variable, info in SERIES.items():
    df = bajar_serie(id_variable, DESDE, HASTA)
    df["id_variable"] = id_variable
    df["variable"] = info["nombre"]
    df["unidad"] = info["unidad"]
    tablas.append(df)
    logging.info(f"{info['nombre']}: {len(df)} filas")  # ⭐ antes era print

series = pd.concat(tablas, ignore_index=True)
series["fecha"] = pd.to_datetime(series["fecha"])
series = series[["fecha", "id_variable", "variable", "unidad", "valor"]]
series = series.sort_values(["variable", "fecha"])  # ⭐ ordenar

os.makedirs("data", exist_ok=True)
series.to_csv("data/series_bcra.csv", index=False)
series.to_parquet("data/series_bcra.parquet", index=False)
logging.info(f"Listo: {len(series)} filas guardadas en data/")  # ⭐