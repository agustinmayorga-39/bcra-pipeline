import logging

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

SERIES_DIARIAS = ["dolar_mayorista", "reservas_internacionales", "tasa_badlar"]
UMBRAL_SALTO = 0.05  # 5%


def detectar_huecos(df: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Devuelve los días hábiles (lunes a viernes) sin dato."""
    calendario = pd.DataFrame({"fecha": pd.date_range(df["fecha"].min(), df["fecha"].max(), freq="B")})
    completo = calendario.merge(df, on="fecha", how="left")
    huecos = completo[completo["valor"].isna()]
    return pd.DataFrame({
        "fecha": huecos["fecha"],
        "variable": variable,
        "tipo": "dia_habil_sin_dato",
        "detalle": "No hay dato en un día de lunes a viernes",
    })


def detectar_saltos(df: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Devuelve los días en que el valor se aleja más del umbral de su promedio de 20 días."""
    df = df.sort_values("fecha").copy()
    df["promedio_20d"] = df["valor"].rolling(20).mean()
    df["desvio"] = df["valor"] / df["promedio_20d"] - 1
    saltos = df[df["desvio"].abs() > UMBRAL_SALTO]
    return pd.DataFrame({
        "fecha": saltos["fecha"],
        "variable": variable,
        "tipo": "salto_brusco",
        "detalle": [f"{d:+.2%} respecto del promedio de 20 días" for d in saltos["desvio"]],
    })


series = pd.read_parquet("data/series_bcra.parquet")

resultados = []
for variable in SERIES_DIARIAS:
    df = series[series["variable"] == variable][["fecha", "valor"]]
    resultados.append(detectar_huecos(df, variable))
    resultados.append(detectar_saltos(df, variable))

anomalias = pd.concat(resultados, ignore_index=True)
anomalias = anomalias.sort_values(["variable", "fecha"])
anomalias.to_csv("data/anomalias.csv", index=False)

logging.info(f"Anomalías encontradas: {len(anomalias)}")
print(anomalias.groupby(["variable", "tipo"]).size())