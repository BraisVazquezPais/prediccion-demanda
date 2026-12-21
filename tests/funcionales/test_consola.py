import pytest

from demanda.consola import SesionConsola

pytestmark = pytest.mark.funcional


def usar_consola(monkeypatch, capsys, respuestas):
    pendientes = iter(respuestas)
    monkeypatch.setattr("builtins.input", lambda texto="": next(pendientes))
    SesionConsola().ejecutar()
    return capsys.readouterr().out


def importar(ruta):
    return ["1", str(ruta), "", ""]


def preprocesar_media():
    return ["2", "2", "12", "", "s"]


def test_cp54_usuario_hace_todo_el_proceso_desde_la_consola(monkeypatch, capsys, csv_demanda, tmp_path):
    modelo = str(tmp_path / "modelo.joblib")
    respuestas = importar(csv_demanda) + preprocesar_media() + ["3", "7", "4", "1", "5", modelo, "6", modelo, "0"]
    salida = usar_consola(monkeypatch, capsys, respuestas)
    assert "Columnas encontradas: Hora, Real, Prevista, Programada" in salida
    assert "AVISO: hay 3 valores inexistentes" in salida
    assert "Preprocesado completado con éxito" in salida
    assert "Separación realizada correctamente" in salida
    assert "Error de test" in salida
    assert "Modelo guardado en " + modelo in salida
    assert "Modelo cargado correctamente" in salida
    assert (tmp_path / "modelo.joblib").exists()


def test_cp55_opcion_del_menu_que_no_existe(monkeypatch, capsys):
    salida = usar_consola(monkeypatch, capsys, ["9", "abc", "0"])
    assert salida.count("Opción no válida") == 2


def test_cp56_pasos_en_un_orden_incorrecto(monkeypatch, capsys):
    salida = usar_consola(monkeypatch, capsys, ["2", "3", "4", "5", "0"])
    assert "Primero tienes que importar un fichero" in salida
    assert "Primero tienes que preprocesar los datos" in salida
    assert "Primero tienes que separar los datos" in salida
    assert "No hay ningún modelo creado" in salida


def test_cp57_importar_un_fichero_que_no_existe(monkeypatch, capsys, tmp_path):
    salida = usar_consola(monkeypatch, capsys, ["1", str(tmp_path / "nada.csv"), "0"])
    assert "ERROR: No se puede abrir el archivo" in salida


def test_cp58_ventana_no_valida_y_se_vuelve_a_intentar(monkeypatch, capsys, csv_demanda):
    respuestas = importar(csv_demanda) + ["2", "2", "cero", "", "s", "2", "12", "", "s", "0"]
    salida = usar_consola(monkeypatch, capsys, respuestas)
    assert "ERROR: El tamaño de la ventana tiene que ser un número entero" in salida
    assert "Modifica las opciones y vuelve a intentarlo" in salida
    assert "Preprocesado completado con éxito" in salida


def test_cp59_el_usuario_no_confirma_el_preprocesado(monkeypatch, capsys, csv_demanda):
    respuestas = importar(csv_demanda) + ["2", "1", "", "n", "0", "3", "0"]
    salida = usar_consola(monkeypatch, capsys, respuestas)
    assert "Preprocesado completado" not in salida
    assert "Primero tienes que preprocesar los datos" in salida


def test_cp60_dias_de_test_no_validos(monkeypatch, capsys, csv_demanda):
    respuestas = importar(csv_demanda) + preprocesar_media() + ["3", "siete", "3", "500", "0"]
    salida = usar_consola(monkeypatch, capsys, respuestas)
    assert "ERROR: los días tienen que ser un número entero" in salida
    assert "ERROR: No hay datos suficientes" in salida


def test_cp61_cargar_un_modelo_que_no_existe(monkeypatch, capsys, tmp_path):
    salida = usar_consola(monkeypatch, capsys, ["6", str(tmp_path / "no.joblib"), "0"])
    assert "ERROR: El archivo" in salida
    assert "no existe" in salida


@pytest.mark.xfail(strict=True, reason="F6: con menos de 8 días la consola dice que el preprocesado ha ido bien con 0 filas")
def test_cp62_dataset_demasiado_corto_para_crear_modelos(monkeypatch, capsys, csv_corto):
    respuestas = importar(csv_corto) + preprocesar_media() + ["0", "3", "0"]
    salida = usar_consola(monkeypatch, capsys, respuestas)
    assert "Preprocesado completado con éxito" not in salida
    assert "ERROR: No hay datos suficientes (hacen falta al menos 8 días)" in salida
    assert "Primero tienes que preprocesar los datos" in salida
