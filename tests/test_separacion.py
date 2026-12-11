import pytest

from demanda import separacion


def test_separar_entrenamiento_test(datos):
    entrenamiento, test = separacion.separar_entrenamiento_test(datos, 10)
    assert len(test) == 10 * 24
    assert entrenamiento.index.max() < test.index.min()
    assert len(entrenamiento) + len(test) == len(datos)


def test_separar_sin_datos_suficientes(datos):
    with pytest.raises(separacion.ErrorSeparacion, match="No hay datos suficientes"):
        separacion.separar_entrenamiento_test(datos, 500)


def test_dias_no_validos(datos):
    with pytest.raises(separacion.ErrorSeparacion):
        separacion.separar_entrenamiento_test(datos, 0)


def test_ventanas_incrementales(datos):
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 7, 7)
    assert len(ventanas) >= 2
    tamanos = [len(v["entrenamiento"]) for v in ventanas]
    assert tamanos == sorted(tamanos)
    for v in ventanas:
        assert v["entrenamiento"].index.max() < v["validacion"].index.min()
        assert v["validacion"].index.max() < v["test"].index.min()
        assert len(v["validacion"]) == 7 * 24
        assert len(v["test"]) == 7 * 24


def test_ventanas_sin_datos_suficientes(datos):
    with pytest.raises(separacion.ErrorSeparacion, match="separación inicial"):
        separacion.ventanas_incrementales(datos, 365, 30, 7, 7)


def test_resumen_ventanas(datos):
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 7, 7)
    resumen = separacion.resumen_ventanas(ventanas)
    assert resumen[0][0] == 1
    assert resumen[0][2] == 7 * 24
