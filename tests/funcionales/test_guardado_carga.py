import pickle

import pytest

from demanda import importacion, preprocesado, caracteristicas, separacion, modelos, evaluacion, persistencia

pytestmark = pytest.mark.funcional


@pytest.fixture
def paquete(csv_demanda):
    serie = importacion.importar_csv(csv_demanda, "Hora", "Real")
    limpia = preprocesado.cambiar_paso(preprocesado.preprocesar(serie, "mediana", "6"), "1h")
    entrenamiento, test = separacion.separar_entrenamiento_test(caracteristicas.crear_caracteristicas(limpia), 7)
    modelo = modelos.crear_modelo("Regresión lineal (Ridge)", alpha=10.0)
    resultado = evaluacion.entrenar_y_evaluar(modelo, entrenamiento, test)
    metricas = {"entrenamiento": resultado["entrenamiento"], "test": resultado["test"]}
    return persistencia.empaquetar(modelo, metricas, "Real", "1h", {"opcion": "mediana", "parametro": "6"}, "Hora")


@pytest.mark.parametrize("extension", [".joblib", ".pkl"])
def test_cp39_usuario_guarda_y_vuelve_a_cargar_el_modelo(paquete, tmp_path, extension):
    ruta = tmp_path / ("modelo" + extension)
    persistencia.guardar(paquete, ruta)
    assert ruta.exists()
    cargado = persistencia.cargar(ruta)
    assert cargado["metodo"] == "Regresión lineal (Ridge)"
    assert cargado["hiperparametros"] == {"alpha": 10.0}
    assert cargado["metricas"] == paquete["metricas"]


def test_cp40_el_modelo_cargado_recuerda_el_preprocesado(paquete, tmp_path):
    persistencia.guardar(paquete, tmp_path / "modelo.joblib")
    cargado = persistencia.cargar(tmp_path / "modelo.joblib")
    assert cargado["preprocesado"] == {"opcion": "mediana", "parametro": "6"}
    assert cargado["paso"] == "1h"
    assert cargado["variable"] == "Real"
    assert cargado["columna_tiempo"] == "Hora"


def test_cp41_la_informacion_del_modelo_cargado_se_muestra(paquete, tmp_path, capsys):
    persistencia.guardar(paquete, tmp_path / "modelo.joblib")
    persistencia.mostrar_en_consola(persistencia.cargar(tmp_path / "modelo.joblib"))
    salida = capsys.readouterr().out
    assert "Modelo cargado correctamente" in salida
    assert "Método: Regresión lineal (Ridge)" in salida
    assert "Hiperparámetros: {'alpha': 10.0}" in salida
    assert "Métricas (test)" in salida


def test_cp42_cargar_un_archivo_que_no_existe(tmp_path):
    with pytest.raises(persistencia.ErrorPersistencia, match="no existe"):
        persistencia.cargar(tmp_path / "no_esta.joblib")


def test_cp43_cargar_un_archivo_corrupto(tmp_path):
    ruta = tmp_path / "roto.pkl"
    ruta.write_bytes(b"\x80\x04 esto no es un modelo")
    with pytest.raises(persistencia.ErrorPersistencia, match="corrupto"):
        persistencia.cargar(ruta)


def test_cp44_cargar_un_csv_como_si_fuera_un_modelo(csv_demanda):
    with pytest.raises(persistencia.ErrorPersistencia):
        persistencia.cargar(csv_demanda)


def test_cp45_cargar_un_archivo_de_otra_aplicacion(tmp_path):
    ruta = tmp_path / "otro.pkl"
    ruta.write_bytes(pickle.dumps({"modelo": None}))
    with pytest.raises(persistencia.ErrorPersistencia, match="no es un modelo guardado"):
        persistencia.cargar(ruta)


def test_cp46_guardar_en_una_carpeta_que_no_existe(paquete, tmp_path):
    with pytest.raises(persistencia.ErrorPersistencia, match="No se puede escribir"):
        persistencia.guardar(paquete, tmp_path / "no_existe" / "modelo.joblib")
