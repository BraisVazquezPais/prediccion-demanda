import pytest

from demanda import modelos, persistencia


def paquete_prueba(datos):
    modelo = modelos.crear_modelo("Regresión lineal (Ridge)")
    modelo.entrenar(datos)
    metricas = {"test": {"MAE": 1.0, "RMSE": 2.0, "MAPE": 0.5}}
    return persistencia.empaquetar(modelo, metricas, "Real", "1h", {"opcion": "media", "parametro": "12"}, "Hora")


@pytest.mark.parametrize("extension", [".joblib", ".pkl"])
def test_guardar_y_cargar(tmp_path, datos, extension):
    paquete = paquete_prueba(datos)
    ruta = tmp_path / ("modelo" + extension)
    persistencia.guardar(paquete, ruta)
    cargado = persistencia.cargar(ruta)
    assert cargado["metodo"] == paquete["metodo"]
    assert cargado["hiperparametros"] == {"alpha": 1.0}
    assert list(cargado["modelo"].predecir(datos)[:3]) == list(paquete["modelo"].predecir(datos)[:3])


def test_describir(datos):
    texto = persistencia.describir(paquete_prueba(datos))
    assert "Regresión lineal" in texto
    assert "MAPE 0.50" in texto


def test_archivo_corrupto(tmp_path):
    ruta = tmp_path / "roto.joblib"
    ruta.write_bytes(b"esto no es un modelo")
    with pytest.raises(persistencia.ErrorPersistencia, match="corrupto"):
        persistencia.cargar(ruta)


def test_archivo_de_otra_aplicacion(tmp_path):
    ruta = tmp_path / "otro.pkl"
    import pickle
    ruta.write_bytes(pickle.dumps([1, 2, 3]))
    with pytest.raises(persistencia.ErrorPersistencia, match="no es un modelo"):
        persistencia.cargar(ruta)


def test_archivo_inexistente(tmp_path):
    with pytest.raises(persistencia.ErrorPersistencia, match="no existe"):
        persistencia.cargar(tmp_path / "nada.joblib")
