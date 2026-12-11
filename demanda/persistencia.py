import pickle
from datetime import datetime

import joblib

CLAVES = ["modelo", "metodo", "descripcion", "hiperparametros", "metricas", "variable", "paso", "preprocesado", "fecha"]


class ErrorPersistencia(Exception):
    pass


def empaquetar(modelo, metricas, variable, paso, preprocesado, columna_tiempo=None):
    return {
        "modelo": modelo,
        "metodo": modelo.nombre,
        "descripcion": modelo.descripcion,
        "hiperparametros": dict(modelo.hiperparametros),
        "metricas": metricas,
        "variable": variable,
        "paso": paso,
        "preprocesado": preprocesado,
        "columna_tiempo": columna_tiempo,
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }


def guardar(paquete, ruta):
    ruta = str(ruta)
    try:
        if ruta.endswith(".pkl"):
            with open(ruta, "wb") as fichero:
                pickle.dump(paquete, fichero)
        else:
            joblib.dump(paquete, ruta)
    except OSError:
        raise ErrorPersistencia("No se puede escribir en " + ruta)


def cargar(ruta):
    ruta = str(ruta)
    try:
        if ruta.endswith(".pkl"):
            with open(ruta, "rb") as fichero:
                paquete = pickle.load(fichero)
        else:
            paquete = joblib.load(ruta)
    except FileNotFoundError:
        raise ErrorPersistencia("El archivo " + ruta + " no existe")
    except Exception:
        raise ErrorPersistencia("Archivo inválido o corrupto: no contiene un modelo que se pueda cargar")
    if not isinstance(paquete, dict) or any(clave not in paquete for clave in CLAVES):
        raise ErrorPersistencia("Archivo inválido: no es un modelo guardado con esta aplicación")
    return paquete


def describir(paquete):
    texto = "Método: " + paquete["metodo"] + "\n"
    texto += "Descripción: " + paquete["descripcion"] + "\n"
    texto += "Variable observada: " + paquete["variable"] + "\n"
    texto += "Paso temporal: " + paquete["paso"] + "\n"
    texto += "Hiperparámetros: " + str(paquete["hiperparametros"]) + "\n"
    for conjunto in paquete["metricas"]:
        m = paquete["metricas"][conjunto]
        texto += "Métricas (" + conjunto + "): MAE " + format(m["MAE"], ".1f") + ", RMSE " + format(m["RMSE"], ".1f") + ", MAPE " + format(m["MAPE"], ".2f") + " %\n"
    texto += "Guardado el " + paquete["fecha"]
    return texto


def mostrar_en_consola(paquete):
    print("=" * 50)
    print("Modelo cargado correctamente")
    print("=" * 50)
    print(describir(paquete))
    print("=" * 50)
