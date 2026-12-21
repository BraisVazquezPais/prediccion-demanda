import pytest

from demanda import importacion, preprocesado, caracteristicas, separacion, modelos, evaluacion, optimizador, persistencia

pytestmark = pytest.mark.funcional


def preparar_dataset(ruta, paquete):
    serie = importacion.importar_csv(ruta, paquete["columna_tiempo"], paquete["variable"])
    config = paquete["preprocesado"]
    limpia = preprocesado.preprocesar(serie, config["opcion"], config["parametro"])
    limpia = preprocesado.cambiar_paso(limpia, paquete["paso"])
    return caracteristicas.crear_caracteristicas(limpia)


@pytest.fixture
def paquete(csv_demanda):
    serie = importacion.importar_csv(csv_demanda, "Hora", "Real")
    limpia = preprocesado.cambiar_paso(preprocesado.preprocesar(serie, "media", "12"), "1h")
    entrenamiento, test = separacion.separar_entrenamiento_test(caracteristicas.crear_caracteristicas(limpia), 7)
    modelo = modelos.crear_modelo("Regresión lineal (Ridge)")
    resultado = evaluacion.entrenar_y_evaluar(modelo, entrenamiento, test)
    return persistencia.empaquetar(modelo, {"test": resultado["test"]}, "Real", "1h", {"opcion": "media", "parametro": "12"}, "Hora")


def test_cp47_usuario_optimiza_el_modelo_con_un_dataset_actualizado(paquete, csv_actualizado):
    datos = preparar_dataset(csv_actualizado, paquete)
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 7, 7)
    resumen = separacion.resumen_ventanas(ventanas)
    assert len(ventanas) == len(resumen) >= 3
    resultado = optimizador.optimizar(paquete["metodo"], datos, ventanas)
    assert resultado["hiperparametros"]["alpha"] in modelos.ModeloLineal.rejilla["alpha"]
    assert len(resultado["busqueda"]) == len(modelos.ModeloLineal.rejilla["alpha"])
    assert resultado["incrementos"] == len(ventanas)
    assert resultado["metrica_general"]["MAPE"] < 5


def test_cp48_se_muestra_el_progreso_de_la_busqueda(paquete, csv_actualizado):
    datos = preparar_dataset(csv_actualizado, paquete)
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 7, 7)
    mensajes = []
    optimizador.optimizar(paquete["metodo"], datos, ventanas, mensajes.append)
    assert mensajes[0].startswith("Combinación 1 de 4")
    assert "métrica general" in mensajes[-1]


def test_cp49_el_modelo_optimizado_se_guarda_y_se_carga(paquete, csv_actualizado, tmp_path):
    datos = preparar_dataset(csv_actualizado, paquete)
    ventanas = separacion.ventanas_incrementales(datos, 20, 7, 7, 7)
    resultado = optimizador.optimizar(paquete["metodo"], datos, ventanas)
    nuevo = persistencia.empaquetar(resultado["modelo"], {"general": resultado["metrica_general"]}, "Real", "1h", paquete["preprocesado"], "Hora")
    persistencia.guardar(nuevo, tmp_path / "optimizado.joblib")
    cargado = persistencia.cargar(tmp_path / "optimizado.joblib")
    assert cargado["hiperparametros"] == resultado["hiperparametros"]


def test_cp50_ventanas_mas_grandes_que_el_dataset(paquete, csv_actualizado):
    datos = preparar_dataset(csv_actualizado, paquete)
    with pytest.raises(separacion.ErrorSeparacion, match="No hay datos suficientes"):
        separacion.ventanas_incrementales(datos, 90, 7, 7, 7)


@pytest.mark.parametrize("dias", [(0, 7, 7, 7), (20, -1, 7, 7), (20, 7, 7, 0)])
def test_cp51_tamanos_de_ventana_no_validos(paquete, csv_actualizado, dias):
    datos = preparar_dataset(csv_actualizado, paquete)
    with pytest.raises(separacion.ErrorSeparacion, match="mayores que cero"):
        separacion.ventanas_incrementales(datos, *dias)


@pytest.mark.xfail(run=False, reason="F5: con menos de 8 días las ventanas incrementales entran en un bucle infinito")
def test_cp52_dataset_actualizado_demasiado_corto(paquete, csv_corto):
    datos = preparar_dataset(csv_corto, paquete)
    with pytest.raises(separacion.ErrorSeparacion, match="menos de 8 días"):
        separacion.ventanas_incrementales(datos, 1, 1, 1, 1)


@pytest.mark.xfail(strict=True, reason="F5: con menos de 8 días el mensaje dice que el dataset abarca nan días")
def test_cp53_separar_un_dataset_demasiado_corto(paquete, csv_corto):
    datos = preparar_dataset(csv_corto, paquete)
    with pytest.raises(separacion.ErrorSeparacion, match="menos de 8 días"):
        separacion.separar_entrenamiento_test(datos, 1)
