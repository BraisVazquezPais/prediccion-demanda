import numpy as np
import pandas as pd
import pytest


def crear_serie(dias, paso="1h"):
    indice = pd.date_range("2025-01-01", periods=int(dias * pd.Timedelta("1D") / pd.Timedelta(paso)), freq=paso)
    horas = np.arange(len(indice)) * pd.Timedelta(paso) / pd.Timedelta("1h")
    valores = 30000 + 5000 * np.sin(horas * 2 * np.pi / 24) + 2000 * (indice.day_of_week < 5)
    return pd.Series(valores, index=indice, name="Real")


@pytest.fixture
def serie():
    return crear_serie(60)


@pytest.fixture
def datos():
    from demanda import caracteristicas
    return caracteristicas.crear_caracteristicas(crear_serie(60))


@pytest.fixture
def csv_valido(tmp_path):
    ruta = tmp_path / "datos.csv"
    lineas = ["Hora;Real;Prevista"]
    for i, fecha in enumerate(pd.date_range("2025-01-01", periods=10, freq="5min")):
        valor = "" if i == 3 else str(25000 + i)
        lineas.append(fecha.strftime("%Y-%m-%d %H:%M") + ";" + valor + ";25000")
    ruta.write_text("\n".join(lineas) + "\n")
    return ruta
