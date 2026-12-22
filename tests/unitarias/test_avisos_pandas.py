import numpy as np
import pandas as pd
import pytest

from demanda import preprocesado


@pytest.fixture
def serie_float32():
    indice = pd.date_range("2025-01-01", periods=8, freq="5min")
    return pd.Series([25000.1, 25010.7, np.nan, 25033.3, 25041.9, np.nan, 25060.4, 25071.2], index=indice, dtype="float32")


@pytest.mark.filterwarnings("error")
def test_rellenar_media_sin_avisos(serie_float32):
    limpia = preprocesado.rellenar_media(serie_float32, 3)
    assert limpia.isna().sum() == 0
    assert limpia.dtype == "float32"


@pytest.mark.filterwarnings("error")
def test_rellenar_mediana_sin_avisos(serie_float32):
    limpia = preprocesado.rellenar_mediana(serie_float32, 3)
    assert limpia.isna().sum() == 0
    assert limpia.dtype == "float32"
