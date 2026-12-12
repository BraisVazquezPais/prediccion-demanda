from demanda import modelos, separacion, caracteristicas, optimizador
from tests.conftest import crear_serie


def test_combinaciones():
    assert len(optimizador.combinaciones({"a": [1, 2], "b": [3, 4, 5]})) == 6
    assert optimizador.combinaciones({}) == [{}]


def test_optimizar():
    datos = caracteristicas.crear_caracteristicas(crear_serie(50))
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 3, 3)
    resultado = optimizador.optimizar("Regresión lineal (Ridge)", datos, ventanas)
    assert resultado["hiperparametros"]["alpha"] in modelos.ModeloLineal.rejilla["alpha"]
    assert len(resultado["busqueda"]) == 4
    assert resultado["incrementos"] == len(ventanas)
    assert resultado["metrica_general"]["MAPE"] < 5
