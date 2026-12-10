import pandas as pd


class ErrorSeparacion(Exception):
    pass


def comprobar_dias(*dias):
    for valor in dias:
        if not isinstance(valor, int) or valor <= 0:
            raise ErrorSeparacion("Los tamaños de las ventanas tienen que ser números enteros de días mayores que cero")


def dias_disponibles(datos):
    return (datos.index.max() - datos.index.min()).days


def separar_entrenamiento_test(datos, dias_test):
    comprobar_dias(dias_test)
    corte = datos.index.max() - pd.Timedelta(days=dias_test)
    entrenamiento = datos[datos.index <= corte]
    test = datos[datos.index > corte]
    if len(entrenamiento) == 0 or len(test) == 0:
        raise ErrorSeparacion("No hay datos suficientes: el dataset abarca " + str(dias_disponibles(datos)) + " días y la ventana de test es de " + str(dias_test))
    return entrenamiento, test

