import os
import pandas as pd
import requests

# Configuración: qué series bajar y en qué período
SERIES = {
    1: {"nombre": "reservas_internacionales", "unidad": "millones de USD"},
    5: {"nombre": "dolar_mayorista", "unidad": "pesos por dólar"},
    7: {"nombre": "tasa_badlar", "unidad": "% anual (TNA)"},
    27: {"nombre": "inflacion_mensual", "unidad": "% mensual"},
}
DESDE = "2024-01-01"
HASTA = "2026-11-30"


def bajar_serie(id_variable: int, desde: str, hasta: str) -> pd.DataFrame:
    """Baja una serie de la API del BCRA y la devuelve como DataFrame."""
    url = f"https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{id_variable}"
    params = {"desde": desde, "hasta": hasta, "limit": 3000}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return pd.DataFrame(r.json()["results"][0]["detalle"])


# Bajar cada serie y juntarlas
tablas = []
for id_variable, info in SERIES.items():
    df = bajar_serie(id_variable, DESDE, HASTA)
    df["id_variable"] = id_variable
    df["variable"] = info["nombre"]
    df["unidad"]= info["unidad"]
    tablas.append(df)
    print(f"{info['nombre']}: {len(df)} filas")

series = pd.concat(tablas, ignore_index=True)
series["fecha"] = pd.to_datetime(series["fecha"])
series = series[["fecha", "id_variable", "variable", "unidad", "valor"]]

# Guardar
os.makedirs("data", exist_ok=True)
series.to_csv("data/series_bcra.csv", index=False)
series.to_parquet("data/series_bcra.parquet", index=False)
print(f"Listo: {len(series)} filas en total")
print(series.head())