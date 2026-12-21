import numpy as np
import pandas as pd
import pytest

from demanda import importacion, preprocesado, caracteristicas, separacion, modelos, evaluacion, persistencia

pytestmark = pytest.mark.funcional


@pytest.fixture
def conjuntos(csv_demanda):
    serie = importacion.importar_csv(csv_demanda, "Hora", "Real")
    limpia = preprocesado.cambiar_paso(preprocesado.preprocesar(serie, "media", "12"), "1h")
    datos = caracteristicas.crear_caracteristicas(limpia)
    return separacion.separar_entrenamiento_test(datos, 7)


@pytest.mark.parametrize("nombre", list(modelos.MODELOS))
def test_cp26_usuario_crea_cada_modelo_y_ve_sus_metricas(conjuntos, nombre):
    entrenamiento, test = conjuntos
    resultado = evaluacion.entrenar_y_evaluar(modelos.crear_modelo(nombre), entrenamiento, test)
    for conjunto in ["entrenamiento", "test"]:
        assert set(resultado[conjunto]) == {"MAE", "RMSE", "MAPE"}
        assert resultado[conjunto]["MAE"] >= 0
    assert resultado["test"]["MAPE"] < 5
    assert resultado["test"]["RMSE"] >= resultado["test"]["MAE"]


def test_cp27_la_grafica_recibe_una_prediccion_por_cada_observacion(conjuntos):
    entrenamiento, test = conjuntos
    resultado = evaluacion.entrenar_y_evaluar(modelos.crear_modelo("Gradient boosting"), entrenamiento, test)
    prediccion = resultado["prediccion"]
    assert isinstance(prediccion, pd.Series)
    assert prediccion.index.equals(test.index)
    assert prediccion.notna().all()


def test_cp28_el_texto_de_las_metricas_se_muestra_bien(conjuntos):
    entrenamiento, test = conjuntos
    resultado = evaluacion.entrenar_y_evaluar(modelos.crear_modelo("Regresión lineal (Ridge)"), entrenamiento, test)
    texto = evaluacion.texto_metricas(resultado["test"])
    assert texto.startswith("MAE: ")
    assert "RMSE: " in texto
    assert texto.endswith(" %")


def test_cp29_prediccion_con_un_modelo_creado(conjuntos):
    entrenamiento, test = conjuntos
    modelo = modelos.crear_modelo("Regresión lineal (Ridge)")
    modelo.entrenar(entrenamiento)
    prediccion = modelo.predecir(test)
    assert len(prediccion) == len(test)
    assert evaluacion.mape(test["valor"], prediccion) < 5


def test_cp30_prediccion_con_un_modelo_cargado_da_lo_mismo(conjuntos, tmp_path):
    entrenamiento, test = conjuntos
    modelo = modelos.crear_modelo("Gradient boosting")
    resultado = evaluacion.entrenar_y_evaluar(modelo, entrenamiento, test)
    paquete = persistencia.empaquetar(modelo, {"test": resultado["test"]}, "Real", "1h", {"opcion": "media", "parametro": "12"}, "Hora")
    persistencia.guardar(paquete, tmp_path / "modelo.joblib")
    cargado = persistencia.cargar(tmp_path / "modelo.joblib")
    prediccion = cargado["modelo"].predecir(test)
    assert np.allclose(prediccion, resultado["prediccion"])


def test_cp31_modelo_que_no_existe():
    with pytest.raises(ValueError, match="Modelo desconocido"):
        modelos.crear_modelo("Red neuronal")


def test_cp32_hiperparametro_que_no_existe():
    with pytest.raises(ValueError, match="Hiperparámetro desconocido"):
        modelos.crear_modelo("Gradient boosting", neuronas=10)


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp33_predecir_con_un_modelo_sin_entrenar(conjuntos):
    _, test = conjuntos
    with pytest.raises(evaluacion.ErrorPrediccion, match="no está entrenado"):
        evaluacion.predecir(modelos.crear_modelo("Regresión lineal (Ridge)"), test)


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp34_predecir_con_datos_que_tienen_huecos(conjuntos):
    entrenamiento, test = conjuntos
    modelo = modelos.crear_modelo("Regresión lineal (Ridge)")
    modelo.entrenar(entrenamiento)
    con_huecos = test.copy()
    con_huecos.iloc[5, con_huecos.columns.get_loc("retardo_1d")] = np.nan
    with pytest.raises(evaluacion.ErrorPrediccion, match="valores inexistentes"):
        evaluacion.predecir(modelo, con_huecos)


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp35_predecir_con_datos_a_los_que_les_faltan_columnas(conjuntos):
    entrenamiento, test = conjuntos
    modelo = modelos.crear_modelo("Gradient boosting")
    modelo.entrenar(entrenamiento)
    with pytest.raises(evaluacion.ErrorPrediccion, match="retardo_7d"):
        evaluacion.predecir(modelo, test.drop(columns=["retardo_7d"]))


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp36_predecir_sin_datos(conjuntos):
    entrenamiento, test = conjuntos
    modelo = modelos.crear_modelo("Gradient boosting")
    modelo.entrenar(entrenamiento)
    with pytest.raises(evaluacion.ErrorPrediccion, match="vacío"):
        evaluacion.predecir(modelo, test.iloc[0:0])


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp37_metricas_con_longitudes_distintas():
    with pytest.raises(evaluacion.ErrorPrediccion, match="mismo número"):
        evaluacion.metricas([100, 200, 300], [100, 200])


@pytest.mark.xfail(strict=True, reason="F7: no se comprueban los datos antes de predecir ni al calcular las métricas")
def test_cp38_metricas_con_una_prediccion_no_valida():
    with pytest.raises(evaluacion.ErrorPrediccion, match="no válidos"):
        evaluacion.metricas([100, 200, 300], [100, np.nan, 300])
