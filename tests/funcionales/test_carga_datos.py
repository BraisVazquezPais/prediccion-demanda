"""FC-1 Carga de datos desde CSV (casos CP-01 a CP-13 del plan de pruebas)."""
import pandas as pd
import pytest

from demanda import importacion, preprocesado
from demanda.importacion import ErrorImportacion

from .conftest import escribir_csv_demanda

pytestmark = pytest.mark.funcional


# ---------- Casos positivos ----------

def test_cp01_abrir_csv_muestra_columnas_y_primeras_filas(csv_demanda):
    columnas = importacion.leer_columnas(csv_demanda)
    vista = importacion.previsualizar(csv_demanda)
    assert columnas == ["Hora", "Real", "Prevista", "Programada"]
    assert list(vista.columns) == columnas
    assert len(vista) == 10


def test_cp02_importar_serie_de_45_dias_con_paso_de_5_minutos(csv_demanda):
    serie = importacion.importar_csv(csv_demanda, "Hora", "Real")
    assert len(serie) == 45 * 288
    assert serie.index[0] == pd.Timestamp("2025-01-01 00:00")
    assert serie.index[-1] == pd.Timestamp("2025-02-14 23:55")
    assert importacion.calcular_paso(serie.index) == pd.Timedelta("5min")
    assert preprocesado.contar_vacios(serie) == 3


def test_cp03_importar_csv_separado_por_punto_y_coma(tmp_path):
    ruta = escribir_csv_demanda(tmp_path / "puntoycoma.csv", 45, separador=";")
    separador, _ = importacion.detectar_formato(ruta)
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    assert separador == ";"
    assert len(serie) == 45 * 288
    assert preprocesado.contar_vacios(serie) == 0


@pytest.mark.xfail(reason="F1: las fechas dd/mm/aaaa se leen como mm/dd/aaaa", strict=True)
def test_cp04_importar_fechas_dia_mes_anio(tmp_path):
    ruta = escribir_csv_demanda(tmp_path / "fechas.csv", 20, formato_fecha="%d/%m/%Y %H:%M")
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    assert serie.index[0] == pd.Timestamp("2025-01-01 00:00")
    assert serie.index[-1] == pd.Timestamp("2025-01-20 23:55")
    assert len(serie) == 20 * 288
    assert preprocesado.contar_vacios(serie) == 0


@pytest.mark.xfail(reason="F2: no se aceptan decimales con coma", strict=True)
def test_cp05_importar_decimales_con_coma(tmp_path):
    ruta = tmp_path / "decimales.csv"
    lineas = ["Hora;Real"]
    for i, fecha in enumerate(pd.date_range("2025-01-01", periods=24, freq="5min")):
        lineas.append(fecha.strftime("%Y-%m-%d %H:%M") + ";" + str(25000 + i) + ",5")
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    assert serie.iloc[0] == pytest.approx(25000.5)
    assert serie.iloc[-1] == pytest.approx(25023.5)
    assert preprocesado.contar_vacios(serie) == 0


# ---------- Casos negativos ----------

def test_cp06_archivo_vacio(tmp_path):
    ruta = tmp_path / "vacio.csv"
    ruta.write_text("", encoding="utf-8")
    with pytest.raises(ErrorImportacion, match="el archivo está vacío"):
        importacion.leer_columnas(ruta)


def test_cp07_imagen_en_vez_de_csv(tmp_path):
    ruta = tmp_path / "foto.png"
    ruta.write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 8)
    with pytest.raises(ErrorImportacion):
        importacion.leer_columnas(ruta)


def test_cp08_archivo_que_no_existe(tmp_path):
    with pytest.raises(ErrorImportacion, match="No se puede abrir el archivo"):
        importacion.importar_csv(tmp_path / "no_existe.csv", "Hora", "Real")


def test_cp09_columna_que_no_esta_en_el_archivo(csv_demanda):
    with pytest.raises(ErrorImportacion, match="La tabla no existe"):
        importacion.importar_csv(csv_demanda, "Fecha", "Real")


def test_cp10_columna_de_tiempo_sin_fechas(csv_demanda):
    with pytest.raises(ErrorImportacion, match="no contiene fechas válidas"):
        importacion.importar_csv(csv_demanda, "Prevista", "Real")


def test_cp11_columna_de_valores_con_texto(tmp_path):
    ruta = tmp_path / "texto.csv"
    lineas = ["Hora,Real,Nota"]
    for fecha in pd.date_range("2025-01-01", periods=24, freq="5min"):
        lineas.append(fecha.strftime("%Y-%m-%d %H:%M") + ",25000,normal")
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    with pytest.raises(ErrorImportacion, match="no contiene números"):
        importacion.importar_csv(ruta, "Hora", "Nota")


def test_cp12_misma_columna_para_tiempo_y_valor(csv_demanda):
    with pytest.raises(ErrorImportacion, match="tienen que ser distintas"):
        importacion.importar_csv(csv_demanda, "Hora", "Hora")


def test_cp13_csv_con_una_sola_fila(tmp_path):
    ruta = tmp_path / "una_fila.csv"
    ruta.write_text("Hora,Real,Prevista\n2025-01-01 00:00,25000,25100\n", encoding="utf-8")
    with pytest.raises(ErrorImportacion, match="No hay suficientes filas para calcular el paso temporal"):
        importacion.importar_csv(ruta, "Hora", "Real")
