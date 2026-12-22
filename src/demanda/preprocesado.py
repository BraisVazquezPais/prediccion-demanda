import math

import pandas as pd


class ErrorPreprocesado(Exception):
    pass


OPCIONES = ["eliminar", "media", "mediana", "constante"]

PASOS = {"5 minutos": "5min", "15 minutos": "15min", "1 hora": "1h"}


def contar_vacios(serie):
    return int(serie.isna().sum())


def eliminar_vacios(serie):
    return serie.dropna()


def rellenar_media(serie, ventana):
    medias = serie.rolling(ventana, center=True, min_periods=1).mean()
    return serie.fillna(medias.astype(serie.dtype))


def rellenar_mediana(serie, ventana):
    medianas = serie.rolling(ventana, center=True, min_periods=1).median()
    return serie.fillna(medianas.astype(serie.dtype))


def rellenar_constante(serie, valor):
    return serie.fillna(valor)


def preprocesar(serie, opcion, parametro=None):
    if opcion not in OPCIONES:
        raise ErrorPreprocesado("Opción de preprocesado desconocida: " + str(opcion))
    if opcion == "eliminar":
        resultado = eliminar_vacios(serie)
    elif opcion == "constante":
        try:
            valor = float(parametro)
        except (TypeError, ValueError):
            raise ErrorPreprocesado("El valor constante tiene que ser un número")
        if not math.isfinite(valor):
            raise ErrorPreprocesado("El valor constante tiene que ser un número finito")
        resultado = rellenar_constante(serie, valor)
    else:
        try:
            ventana = int(parametro)
        except (TypeError, ValueError):
            raise ErrorPreprocesado("El tamaño de la ventana tiene que ser un número entero")
        if ventana < 1:
            raise ErrorPreprocesado("El tamaño de la ventana tiene que ser mayor que cero")
        if opcion == "media":
            resultado = rellenar_media(serie, ventana)
        else:
            resultado = rellenar_mediana(serie, ventana)

    quedan = contar_vacios(resultado)
    if quedan > 0:
        raise ErrorPreprocesado("Quedan " + str(quedan) + " valores sin rellenar. Prueba con una ventana más grande o con otra opción")
    if len(resultado) == 0:
        raise ErrorPreprocesado("Después del preprocesado no queda ningún dato")
    return resultado


def cambiar_paso(serie, paso):
    if paso not in PASOS.values():
        raise ErrorPreprocesado("Paso temporal no válido: " + str(paso))
    if len(serie.dropna()) < 2:
        raise ErrorPreprocesado("Hacen falta al menos dos datos para cambiar el paso temporal")
    actual = serie.index.to_series().diff().dropna().mode().iloc[0]
    if pd.Timedelta(paso) < actual:
        raise ErrorPreprocesado("El paso elegido es menor que el de los datos (" + str(actual) + ")")
    return serie.resample(paso).mean().dropna()
