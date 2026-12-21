"""FC-2 Preprocesado de los datos importados (casos CP-14 a CP-25 del plan de pruebas)."""
import pandas as pd
import pytest

from demanda import importacion, preprocesado
from demanda.preprocesado import ErrorPreprocesado

from .conftest import escribir_csv_demanda

pytestmark = pytest.mark.funcional


@pytest.fixture
def serie_importada(csv_demanda):
    return importacion.importar_csv(csv_demanda, "Hora", "Real")


# ---------- Casos positivos ----------

def test_cp14_eliminar_filas(serie_importada):
    resultado = preprocesado.preprocesar(serie_importada, "eliminar")
    assert preprocesado.contar_vacios(resultado) == 0
    assert len(resultado) == len(serie_importada) - 3


def test_cp15_rellenar_con_media_de_ventana(serie_importada):
    resultado = preprocesado.preprocesar(serie_importada, "media", 12)
    assert preprocesado.contar_vacios(resultado) == 0
    assert len(resultado) == len(serie_importada)
    for posicion in (10, 11, 500):
        vecinos = serie_importada.iloc[posicion - 6:posicion + 7].dropna()
        assert vecinos.min() <= resultado.iloc[posicion] <= vecinos.max()


def test_cp16_rellenar_con_mediana_de_ventana(serie_importada):
    resultado = preprocesado.preprocesar(serie_importada, "mediana", 12)
    esperadas = serie_importada.rolling(12, center=True, min_periods=1).median()
    assert preprocesado.contar_vacios(resultado) == 0
    for posicion in (10, 11, 500):
        assert resultado.iloc[posicion] == pytest.approx(esperadas.iloc[posicion])


def test_cp17_rellenar_con_valor_constante(serie_importada):
    resultado = preprocesado.preprocesar(serie_importada, "constante", "30000")
    assert preprocesado.contar_vacios(resultado) == 0
    for posicion in (10, 11, 500):
        assert resultado.iloc[posicion] == 30000


def test_cp18_cambiar_paso_a_una_hora(serie_importada):
    limpia = preprocesado.preprocesar(serie_importada, "media", 12)
    horaria = preprocesado.cambiar_paso(limpia, "1h")
    assert len(horaria) == 45 * 24
    assert horaria.index[1] - horaria.index[0] == pd.Timedelta("1h")
    assert horaria.iloc[0] == pytest.approx(limpia.iloc[:12].mean())


# ---------- Casos negativos ----------

def test_cp19_ventana_que_no_es_un_numero(serie_importada):
    with pytest.raises(ErrorPreprocesado, match="número entero"):
        preprocesado.preprocesar(serie_importada, "media", "doce")


def test_cp20_ventana_de_cero(serie_importada):
    with pytest.raises(ErrorPreprocesado, match="mayor que cero"):
        preprocesado.preprocesar(serie_importada, "mediana", 0)


def test_cp21_ventana_pequena_para_un_hueco_grande(tmp_path):
    ruta = escribir_csv_demanda(tmp_path / "hueco.csv", 10, huecos=set(range(100, 140)))
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    with pytest.raises(ErrorPreprocesado, match=r"Quedan \d+ valores sin rellenar"):
        preprocesado.preprocesar(serie, "media", 3)


def test_cp22_constante_que_no_es_un_numero(serie_importada):
    with pytest.raises(ErrorPreprocesado, match="tiene que ser un número"):
        preprocesado.preprocesar(serie_importada, "constante", "treinta mil")


@pytest.mark.xfail(reason="F3: se acepta un valor constante infinito o nan", strict=True)
@pytest.mark.parametrize("valor", ["inf", "-inf", "nan"])
def test_cp23_constante_no_finita(serie_importada, valor):
    with pytest.raises(ErrorPreprocesado, match="tiene que ser un número finito"):
        preprocesado.preprocesar(serie_importada, "constante", valor)


def test_cp24_paso_menor_que_el_de_los_datos(serie_importada):
    horaria = preprocesado.cambiar_paso(preprocesado.preprocesar(serie_importada, "eliminar"), "1h")
    with pytest.raises(ErrorPreprocesado, match="menor que el de los datos"):
        preprocesado.cambiar_paso(horaria, "15min")


@pytest.mark.xfail(reason="F4: cambiar el paso con un solo dato da IndexError", strict=True)
def test_cp25_cambiar_paso_con_un_solo_dato(tmp_path):
    ruta = escribir_csv_demanda(tmp_path / "un_dato.csv", 1, huecos=set(range(1, 288)))
    serie = importacion.importar_csv(ruta, "Hora", "Real")
    un_dato = preprocesado.preprocesar(serie, "eliminar")
    with pytest.raises(ErrorPreprocesado, match="al menos dos datos"):
        preprocesado.cambiar_paso(un_dato, "1h")
