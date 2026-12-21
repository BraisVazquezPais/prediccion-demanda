import pandas as pd


class ErrorSeparacion(Exception):
    pass


def comprobar_dias(*dias):
    for valor in dias:
        if not isinstance(valor, int) or valor <= 0:
            raise ErrorSeparacion("Los tamaños de las ventanas tienen que ser números enteros de días mayores que cero")


def comprobar_datos(datos):
    if len(datos) == 0:
        raise ErrorSeparacion("No hay datos: el dataset tiene menos de 8 días y no se pueden calcular los retardos")


def dias_disponibles(datos):
    return (datos.index.max() - datos.index.min()).days


def separar_entrenamiento_test(datos, dias_test):
    comprobar_dias(dias_test)
    comprobar_datos(datos)
    corte = datos.index.max() - pd.Timedelta(days=dias_test)
    entrenamiento = datos[datos.index <= corte]
    test = datos[datos.index > corte]
    if len(entrenamiento) == 0 or len(test) == 0:
        raise ErrorSeparacion("No hay datos suficientes: el dataset abarca " + str(dias_disponibles(datos)) + " días y la ventana de test es de " + str(dias_test))
    return entrenamiento, test


def ventanas_incrementales(datos, dias_inicial, dias_incremento, dias_validacion, dias_test):
    comprobar_dias(dias_inicial, dias_incremento, dias_validacion, dias_test)
    comprobar_datos(datos)
    inicio = datos.index.min()
    paso = datos.index.to_series().diff().dropna().min()
    limite = datos.index.max() + paso
    ventanas = []
    k = 0
    while True:
        fin_entrenamiento = inicio + pd.Timedelta(days=dias_inicial + k * dias_incremento)
        fin_validacion = fin_entrenamiento + pd.Timedelta(days=dias_validacion)
        fin_test = fin_validacion + pd.Timedelta(days=dias_test)
        if fin_test > limite:
            break
        entrenamiento = datos[datos.index < fin_entrenamiento]
        validacion = datos[(datos.index >= fin_entrenamiento) & (datos.index < fin_validacion)]
        test = datos[(datos.index >= fin_validacion) & (datos.index < fin_test)]
        if len(entrenamiento) > 0 and len(validacion) > 0 and len(test) > 0:
            ventanas.append({"entrenamiento": entrenamiento, "validacion": validacion, "test": test})
        k += 1
    if len(ventanas) == 0:
        necesarios = dias_inicial + dias_validacion + dias_test
        raise ErrorSeparacion("No hay datos suficientes para una separación inicial: hacen falta " + str(necesarios) + " días y el dataset abarca " + str(dias_disponibles(datos)))
    return ventanas


def resumen_ventanas(ventanas):
    filas = []
    for i, v in enumerate(ventanas):
        filas.append((i + 1, len(v["entrenamiento"]), len(v["validacion"]), len(v["test"])))
    return filas
