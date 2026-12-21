import csv

import pandas as pd


class ErrorImportacion(Exception):
    pass


def detectar_formato(ruta):
    try:
        with open(ruta, "r", encoding="utf-8-sig", newline="") as fichero:
            muestra = fichero.read(4096)
    except UnicodeDecodeError:
        raise ErrorImportacion("Archivo corrupto: no se puede leer como texto")
    except OSError:
        raise ErrorImportacion("No se puede abrir el archivo")
    if not muestra.strip():
        raise ErrorImportacion("Formato de archivo inválido: el archivo está vacío")
    try:
        dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t|")
    except csv.Error:
        raise ErrorImportacion("Formato de archivo inválido: no se reconoce el separador de columnas")
    return dialecto.delimiter, dialecto.quotechar


def leer_columnas(ruta):
    separador, comillas = detectar_formato(ruta)
    try:
        cabecera = pd.read_csv(ruta, sep=separador, quotechar=comillas, nrows=0, encoding="utf-8-sig")
    except Exception:
        raise ErrorImportacion("Archivo corrupto: no se puede leer el encabezado")
    columnas = [str(c) for c in cabecera.columns]
    if len(columnas) < 2:
        raise ErrorImportacion("Formato de archivo inválido: se necesitan al menos dos columnas")
    return columnas


def previsualizar(ruta, filas=10):
    separador, comillas = detectar_formato(ruta)
    try:
        return pd.read_csv(ruta, sep=separador, quotechar=comillas, nrows=filas, encoding="utf-8-sig")
    except Exception:
        raise ErrorImportacion("Archivo corrupto: no se pueden leer las primeras filas")


def calcular_paso(indice):
    diferencias = indice.to_series().diff().dropna()
    if len(diferencias) == 0:
        raise ErrorImportacion("No hay suficientes filas para calcular el paso temporal")
    return diferencias.mode().iloc[0]


def importar_csv(ruta, columna_tiempo, columna_valor):
    if columna_tiempo == columna_valor:
        raise ErrorImportacion("La columna de tiempo y la de valores tienen que ser distintas")
    separador, comillas = detectar_formato(ruta)
    try:
        df = pd.read_csv(ruta, sep=separador, quotechar=comillas, usecols=[columna_tiempo, columna_valor], encoding="utf-8-sig")
    except ValueError:
        raise ErrorImportacion("La tabla no existe: el archivo no tiene las columnas " + columna_tiempo + " y " + columna_valor)
    except pd.errors.ParserError:
        raise ErrorImportacion("Archivo corrupto: hay filas con un número de columnas incorrecto")
    if len(df) == 0:
        raise ErrorImportacion("El archivo no tiene datos")

    if pd.api.types.is_numeric_dtype(df[columna_tiempo]):
        raise ErrorImportacion("La columna " + columna_tiempo + " no contiene fechas válidas")
    textos_fecha = df[columna_tiempo].astype(str)
    dia_primero = bool(textos_fecha.str.contains("/", regex=False).any())
    fechas = pd.to_datetime(df[columna_tiempo], errors="coerce", dayfirst=dia_primero)
    if fechas.isna().all():
        raise ErrorImportacion("La columna " + columna_tiempo + " no contiene fechas válidas")
    columna = df[columna_valor]
    if not pd.api.types.is_numeric_dtype(columna):
        columna = columna.astype(str).str.replace(",", ".", regex=False)
    valores = pd.to_numeric(columna, errors="coerce").astype("float32")
    if valores.isna().all():
        raise ErrorImportacion("La columna " + columna_valor + " no contiene números")

    serie = pd.Series(valores.to_numpy(), index=pd.DatetimeIndex(fechas), name=columna_valor)
    serie = serie[serie.index.notna()]
    serie = serie[~serie.index.duplicated()].sort_index()
    paso = calcular_paso(serie.index)
    indice_completo = pd.date_range(serie.index.min(), serie.index.max(), freq=paso)
    return serie.reindex(indice_completo)
