import numpy as np
import pytest

from demanda import modelos, evaluacion, separacion, caracteristicas


def test_caracteristicas_retardos(serie):
    tabla = caracteristicas.crear_caracteristicas(serie)
    fila = tabla.index[0]
    assert tabla.isna().sum().sum() == 0
    assert tabla.loc[fila, "retardo_7d"] == serie[fila - np.timedelta64(7, "D")]


def test_crear_todos_los_modelos():
    for nombre in modelos.MODELOS:
        assert modelos.crear_modelo(nombre).nombre == nombre


def test_modelo_desconocido():
    with pytest.raises(ValueError):
        modelos.crear_modelo("no existe")


def test_hiperparametro_desconocido():
    with pytest.raises(ValueError):
        modelos.crear_modelo("Regresión lineal (Ridge)", profundidad=3)


@pytest.mark.parametrize("nombre", list(modelos.MODELOS))
def test_modelos_aprenden_la_serie(datos, nombre):
    entrenamiento, test = separacion.separar_entrenamiento_test(datos, 7)
    resultado = evaluacion.entrenar_y_evaluar(modelos.crear_modelo(nombre), entrenamiento, test)
    assert resultado["test"]["MAPE"] < 2
    assert len(resultado["prediccion"]) == len(test)
    assert "MAE" in resultado["entrenamiento"]


def test_metricas():
    resultado = evaluacion.metricas([100, 200], [110, 180])
    assert resultado["MAE"] == 15
    assert round(resultado["MAPE"], 2) == 10
    assert round(resultado["RMSE"], 2) == round(np.sqrt(250), 2)


def test_mape_ignora_ceros():
    assert evaluacion.mape([0, 100], [5, 110]) == 10
