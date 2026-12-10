import pandas as pd
import pytest

from demanda import importacion


def test_detecta_separador_punto_y_coma(csv_valido):
    separador, _ = importacion.detectar_formato(csv_valido)
    assert separador == ";"


def test_detecta_separador_coma(tmp_path):
    ruta = tmp_path / "coma.csv"
    ruta.write_text("Hora,Real\n2025-01-01 00:00,1\n2025-01-01 01:00,2\n2025-01-01 02:00,3\n")
    assert importacion.detectar_formato(ruta)[0] == ","


def test_leer_columnas(csv_valido):
    assert importacion.leer_columnas(csv_valido) == ["Hora", "Real", "Prevista"]


def test_previsualizar(csv_valido):
    assert len(importacion.previsualizar(csv_valido, 5)) == 5


def test_importar_convierte_tipos_y_detecta_vacios(csv_valido):
    serie = importacion.importar_csv(csv_valido, "Hora", "Real")
    assert isinstance(serie.index, pd.DatetimeIndex)
    assert serie.dtype == "float32"
    assert len(serie) == 10
    assert serie.isna().sum() == 1


def test_importar_rellena_pasos_que_faltan(tmp_path):
    ruta = tmp_path / "huecos.csv"
    ruta.write_text("Hora,Real\n2025-01-01 00:00,1\n2025-01-01 01:00,2\n2025-01-01 03:00,4\n2025-01-01 04:00,5\n")
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    assert len(serie) == 5
    assert serie.isna().sum() == 1


def test_archivo_vacio(tmp_path):
    ruta = tmp_path / "vacio.csv"
    ruta.write_text("")
    with pytest.raises(importacion.ErrorImportacion, match="Formato de archivo inválido"):
        importacion.leer_columnas(ruta)


def test_archivo_binario(tmp_path):
    ruta = tmp_path / "corrupto.csv"
    ruta.write_bytes(bytes(range(256)) * 20)
    with pytest.raises(importacion.ErrorImportacion):
        importacion.leer_columnas(ruta)


def test_columna_inexistente(csv_valido):
    with pytest.raises(importacion.ErrorImportacion, match="La tabla no existe"):
        importacion.importar_csv(csv_valido, "Fecha", "Real")


def test_columna_sin_fechas(csv_valido):
    with pytest.raises(importacion.ErrorImportacion, match="fechas"):
        importacion.importar_csv(csv_valido, "Prevista", "Real")
