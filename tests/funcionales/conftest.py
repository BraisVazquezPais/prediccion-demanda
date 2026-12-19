import numpy as np
import pandas as pd
import pytest


def escribir_csv_demanda(ruta, dias, separador=",", huecos=None, formato_fecha="%Y-%m-%d %H:%M:%S"):
    fechas = pd.date_range("2025-01-01", periods=dias * 288, freq="5min")
    horas = np.arange(len(fechas)) / 12
    real = 28000 + 5000 * np.sin(horas * 2 * np.pi / 24) + 2500 * (fechas.day_of_week < 5)
    lineas = [separador.join(["Hora", "Real", "Prevista", "Programada"])]
    for i, fecha in enumerate(fechas):
        valor = "" if huecos is not None and i in huecos else format(real[i], ".1f")
        lineas.append(separador.join([fecha.strftime(formato_fecha), valor, format(real[i] + 150, ".1f"), format(real[i] - 100, ".1f")]))
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


@pytest.fixture
def csv_demanda(tmp_path):
    return escribir_csv_demanda(tmp_path / "demanda.csv", 45, huecos={10, 11, 500})


@pytest.fixture
def csv_actualizado(tmp_path):
    return escribir_csv_demanda(tmp_path / "actualizado.csv", 60, huecos={20, 3000})


@pytest.fixture
def csv_corto(tmp_path):
    return escribir_csv_demanda(tmp_path / "corto.csv", 5)
