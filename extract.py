import os
import pandas as pd
import requests


def bajar_serie(id_variable: int, desde: str, hasta: str) -> pd.DataFrame:
    """Baja una serie de la API del BCRA y la devuelve como DataFrame."""
    url = f"https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{id_variable}"
    params = {"desde": desde, "hasta": hasta, "limit": 3000}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return pd.DataFrame(r.json()["results"][0]["detalle"])


dolar = bajar_serie(5, "2024-01-01", "2026-11-30")

os.makedirs("data", exist_ok=True)
dolar.to_csv("data/dolar.csv", index=False)
dolar.to_parquet("data/dolar.parquet", index=False)

print(f"Listo: {len(dolar)} filas guardadas en la carpeta data/")