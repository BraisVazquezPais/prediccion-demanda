import numpy as np
import pandas as pd


def mae(real, prediccion):
    return float(np.mean(np.abs(np.asarray(real, dtype=float) - np.asarray(prediccion, dtype=float))))


def rmse(real, prediccion):
    return float(np.sqrt(np.mean((np.asarray(real, dtype=float) - np.asarray(prediccion, dtype=float)) ** 2)))


def mape(real, prediccion):
    real = np.asarray(real, dtype=float)
    prediccion = np.asarray(prediccion, dtype=float)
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
    prediccion_entrenamiento = modelo.predecir(entrenamiento)
    prediccion_test = pd.Series(modelo.predecir(test), index=test.index)
    return {
        "entrenamiento": metricas(entrenamiento["valor"], prediccion_entrenamiento),
        "test": metricas(test["valor"], prediccion_test),
        "prediccion": prediccion_test,
    }


def texto_metricas(resultado):
    return "MAE: " + format(resultado["MAE"], ".1f") + "   RMSE: " + format(resultado["RMSE"], ".1f") + "   MAPE: " + format(resultado["MAPE"], ".2f") + " %"
