import numpy as np
import pandas as pd
from sklearn.exceptions import NotFittedError

COLUMNAS = ["hora", "dia_semana", "hora_semana", "mes", "retardo_1d", "retardo_7d"]


class ErrorPrediccion(ValueError):
    pass


def comprobar(real, prediccion):
    real = np.asarray(real, dtype=float)
    prediccion = np.asarray(prediccion, dtype=float)
    if len(real) != len(prediccion):
        raise ErrorPrediccion("La predicción y los valores reales no tienen el mismo número de datos (" + str(len(prediccion)) + " y " + str(len(real)) + ")")
    if not np.isfinite(prediccion).all():
        raise ErrorPrediccion("La predicción tiene valores no válidos (vacíos o infinitos)")
    return real, prediccion


def predecir(modelo, datos):
    if len(datos) == 0:
        raise ErrorPrediccion("No se puede predecir: el conjunto de datos está vacío")
    faltan = [c for c in COLUMNAS if c not in datos.columns]
    if len(faltan) > 0:
        raise ErrorPrediccion("Faltan columnas para predecir: " + ", ".join(faltan))
    if datos[COLUMNAS].isna().any().any():
        raise ErrorPrediccion("Los datos para predecir tienen valores inexistentes")
    try:
        prediccion = modelo.predecir(datos)
    except NotFittedError:
        raise ErrorPrediccion("El modelo no está entrenado: primero hay que crearlo o cargarlo")
    return pd.Series(prediccion, index=datos.index)


def mae(real, prediccion):
    real, prediccion = comprobar(real, prediccion)
    return float(np.mean(np.abs(real - prediccion)))


def rmse(real, prediccion):
    real, prediccion = comprobar(real, prediccion)
    return float(np.sqrt(np.mean((real - prediccion) ** 2)))


def mape(real, prediccion):
    real, prediccion = comprobar(real, prediccion)
    validos = real != 0
    if not validos.any():
        raise ValueError("No se puede calcular el MAPE si todos los valores reales son cero")
    return float(np.mean(np.abs((real[validos] - prediccion[validos]) / real[validos])) * 100)


def metricas(real, prediccion):
    return {"MAE": mae(real, prediccion), "RMSE": rmse(real, prediccion), "MAPE": mape(real, prediccion)}


def media_metricas(lista):
    return {clave: float(np.mean([m[clave] for m in lista])) for clave in ["MAE", "RMSE", "MAPE"]}


def entrenar_y_evaluar(modelo, entrenamiento, test):
    if len(entrenamiento) == 0 or len(test) == 0:
        raise ValueError("Los conjuntos de entrenamiento y test no pueden estar vacíos")
    modelo.entrenar(entrenamiento)
    prediccion_entrenamiento = predecir(modelo, entrenamiento)
    prediccion_test = predecir(modelo, test)
    return {
        "entrenamiento": metricas(entrenamiento["valor"], prediccion_entrenamiento),
        "test": metricas(test["valor"], prediccion_test),
        "prediccion": prediccion_test,
    }


def texto_metricas(resultado):
    return "MAE: " + format(resultado["MAE"], ".1f") + "   RMSE: " + format(resultado["RMSE"], ".1f") + "   MAPE: " + format(resultado["MAPE"], ".2f") + " %"
