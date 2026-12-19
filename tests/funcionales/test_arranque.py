import pytest

from demanda.consola import SesionConsola

pytestmark = pytest.mark.funcional


def test_la_aplicacion_arranca_y_se_cierra(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda texto="": "0")
    SesionConsola().ejecutar()
    salida = capsys.readouterr().out
    assert "PREVISIÓN DE DEMANDA" in salida
    assert "1. Importar fichero CSV" in salida
