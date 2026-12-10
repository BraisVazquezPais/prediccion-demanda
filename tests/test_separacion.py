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

