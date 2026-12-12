from itertools import product

import pandas as pd

from demanda import modelos, evaluacion


def combinaciones(rejilla):
    if len(rejilla) == 0:
        return [{}]
    claves = list(rejilla)
    lista = []
    for valores in product(*[rejilla[c] for c in claves]):
        lista.append(dict(zip(claves, valores)))
    return lista


def error_validacion(nombre_modelo, hiperparametros, ventanas):
    errores = []
    for v in ventanas:
        modelo = modelos.crear_modelo(nombre_modelo, **hiperparametros)
        modelo.entrenar(v["entrenamiento"])
        prediccion = modelo.predecir(v["validacion"])
        errores.append(evaluacion.mape(v["validacion"]["valor"], prediccion))
    return sum(errores) / len(errores)


def metrica_general(nombre_modelo, hiperparametros, ventanas):
    resultados = []
    for v in ventanas:
        modelo = modelos.crear_modelo(nombre_modelo, **hiperparametros)
        modelo.entrenar(pd.concat([v["entrenamiento"], v["validacion"]]))
        prediccion = modelo.predecir(v["test"])
        resultados.append(evaluacion.metricas(v["test"]["valor"], prediccion))
    return evaluacion.media_metricas(resultados)


def optimizar(nombre_modelo, datos, ventanas, avisar=None):
    clase = modelos.MODELOS[nombre_modelo]
    opciones = combinaciones(clase.rejilla)
    busqueda = []
    mejor = None
    for i, hiperparametros in enumerate(opciones):
        error = error_validacion(nombre_modelo, hiperparametros, ventanas)
        busqueda.append((hiperparametros, error))
        if mejor is None or error < mejor[1]:
            mejor = (hiperparametros, error)
        if avisar is not None:
            avisar("Combinación " + str(i + 1) + " de " + str(len(opciones)) + ": " + str(hiperparametros) + " -> MAPE validación " + format(error, ".2f") + " %")

    if avisar is not None:
        avisar("Calculando la métrica general con los conjuntos de test...")
    general = metrica_general(nombre_modelo, mejor[0], ventanas)

    modelo_final = modelos.crear_modelo(nombre_modelo, **mejor[0])
    modelo_final.entrenar(datos)
    return {
        "modelo": modelo_final,
        "hiperparametros": mejor[0],
        "error_validacion": mejor[1],
        "metrica_general": general,
        "busqueda": busqueda,
        "incrementos": len(ventanas),
    }
