import numpy as np
import pandas as pd
import pytest

from demanda import preprocesado


def serie_con_huecos():
    indice = pd.date_range("2025-01-01", periods=6, freq="1h")
    return pd.Series([10, np.nan, 30, 40, np.nan, 60], index=indice, dtype=float)


def test_contar_vacios():
    assert preprocesado.contar_vacios(serie_con_huecos()) == 2


def test_eliminar():
    resultado = preprocesado.preprocesar(serie_con_huecos(), "eliminar")
    assert len(resultado) == 4


def test_rellenar_media():
    resultado = preprocesado.preprocesar(serie_con_huecos(), "media", 3)
    assert resultado.iloc[1] == 20
    assert resultado.iloc[4] == 50


def test_rellenar_mediana():
    resultado = preprocesado.preprocesar(serie_con_huecos(), "mediana", 3)
    assert resultado.isna().sum() == 0


def test_rellenar_constante():
    resultado = preprocesado.preprocesar(serie_con_huecos(), "constante", "7")
    assert resultado.iloc[1] == 7


def test_ventana_no_valida():
    with pytest.raises(preprocesado.ErrorPreprocesado):
        preprocesado.preprocesar(serie_con_huecos(), "media", "abc")


def test_ventana_pequena_deja_huecos():
    indice = pd.date_range("2025-01-01", periods=7, freq="1h")
    serie = pd.Series([1, np.nan, np.nan, np.nan, np.nan, np.nan, 7], index=indice, dtype=float)
    with pytest.raises(preprocesado.ErrorPreprocesado, match="Quedan"):
        preprocesado.preprocesar(serie, "media", 3)


def test_opcion_desconocida():
    with pytest.raises(preprocesado.ErrorPreprocesado):
        preprocesado.preprocesar(serie_con_huecos(), "inventada")


def test_cambiar_paso():
    indice = pd.date_range("2025-01-01", periods=24, freq="5min")
    serie = pd.Series(range(24), index=indice, dtype=float)
    horaria = preprocesado.cambiar_paso(serie, "1h")
    assert len(horaria) == 2
    assert horaria.iloc[0] == 5.5


def test_no_se_puede_bajar_el_paso():
    indice = pd.date_range("2025-01-01", periods=5, freq="1h")
    with pytest.raises(preprocesado.ErrorPreprocesado):
        preprocesado.cambiar_paso(pd.Series(range(5), index=indice, dtype=float), "5min")
