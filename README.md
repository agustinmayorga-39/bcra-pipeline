# BCRA Pipeline

Pipeline de datos en Python que extrae series económicas de la API pública del Banco Central de la República Argentina (BCRA) y las guarda listas para analizar.

## Qué hace hoy

## Qué hace hoy

- Descarga cuatro series de la API de Estadísticas Monetarias v4.0 del BCRA:
  - Reservas internacionales (millones de USD)
  - Tipo de cambio mayorista (pesos por dólar)
  - Tasa BADLAR de bancos privados (% anual)
  - Inflación mensual (%)
- Las une en una sola tabla en formato largo: `fecha`, `id_variable`, `variable`, `valor`.
- Guarda el resultado en `data/` en formato **CSV** y **Parquet**.

## Tecnologías

- Python
- pandas
- requests
- Parquet (pyarrow)

## Cómo ejecutarlo

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python extract.py
```

## Próximos pasos

- Sumar más series: reservas, tasa BADLAR e inflación.
- Limpieza y validación de datos: huecos, feriados y valores fuera de rango.
- Control de calidad automático que detecte y explique anomalías.
- Carga en BigQuery.