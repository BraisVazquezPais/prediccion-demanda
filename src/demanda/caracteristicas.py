import pandas as pd


def crear_caracteristicas(serie):
    df = pd.DataFrame({"valor": serie.astype(float)})
    df["hora"] = df.index.hour
    df["dia_semana"] = df.index.day_of_week
    df["hora_semana"] = df["dia_semana"] * 24 + df["hora"]
    df["mes"] = df.index.month
    df["retardo_1d"] = serie.reindex(serie.index - pd.Timedelta(days=1)).to_numpy()
    df["retardo_7d"] = serie.reindex(serie.index - pd.Timedelta(days=7)).to_numpy()
    return df.dropna()
