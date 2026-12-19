import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge


class Modelo:
    nombre = "Modelo"
    descripcion = ""
    libreria = ""
    por_defecto = {}
    rejilla = {}

    def __init__(self, **hiperparametros):
        self.hiperparametros = dict(self.por_defecto)
        for clave in hiperparametros:
            if clave not in self.por_defecto:
                raise ValueError("Hiperparámetro desconocido para " + self.nombre + ": " + clave)
            self.hiperparametros[clave] = hiperparametros[clave]

    def entrenar(self, datos):
        raise NotImplementedError

    def predecir(self, datos):
        raise NotImplementedError


class ModeloIngenuo(Modelo):
    nombre = "Ingenuo semanal"
    descripcion = "Predice que la demanda será igual a la del mismo instante de la semana anterior. Sirve de referencia."
    libreria = "pandas"

    def entrenar(self, datos):
        pass

    def predecir(self, datos):
        return datos["retardo_7d"].to_numpy()


class ModeloLineal(Modelo):
    nombre = "Regresión lineal (Ridge)"
    descripcion = "Regresión lineal con regularización L2 sobre la hora de la semana, el mes y la demanda de 1 y 7 días antes."
    libreria = "scikit-learn"
    por_defecto = {"alpha": 1.0}
    rejilla = {"alpha": [0.1, 1.0, 10.0, 100.0]}

    def __init__(self, **hiperparametros):
        super().__init__(**hiperparametros)
        self.modelo = Ridge(alpha=self.hiperparametros["alpha"])
        self.columnas = None

    def preparar(self, datos):
        x = pd.get_dummies(datos[["hora_semana", "mes", "retardo_1d", "retardo_7d"]], columns=["hora_semana", "mes"], dtype=float)
        if self.columnas is not None:
            x = x.reindex(columns=self.columnas, fill_value=0.0)
        return x

    def entrenar(self, datos):
        x = self.preparar(datos)
        self.columnas = list(x.columns)
        self.modelo.fit(x, datos["valor"])

    def predecir(self, datos):
        return self.modelo.predict(self.preparar(datos))


class ModeloGradiente(Modelo):
    nombre = "Gradient boosting"
    descripcion = "Conjunto de árboles de decisión entrenados uno tras otro corrigiendo el error del anterior (HistGradientBoosting)."
    libreria = "scikit-learn"
    por_defecto = {"max_iter": 200, "learning_rate": 0.1, "max_depth": 8}
    rejilla = {"max_iter": [100, 200], "learning_rate": [0.05, 0.1]}
    columnas = ["hora", "dia_semana", "hora_semana", "mes", "retardo_1d", "retardo_7d"]

    def __init__(self, **hiperparametros):
        super().__init__(**hiperparametros)
        self.modelo = HistGradientBoostingRegressor(random_state=0, **self.hiperparametros)

    def entrenar(self, datos):
        self.modelo.fit(datos[self.columnas], datos["valor"])

    def predecir(self, datos):
        return self.modelo.predict(datos[self.columnas])


MODELOS = {
    ModeloLineal.nombre: ModeloLineal,
    ModeloGradiente.nombre: ModeloGradiente,
    ModeloIngenuo.nombre: ModeloIngenuo,
}


def crear_modelo(nombre, **hiperparametros):
    if nombre not in MODELOS:
        raise ValueError("Modelo desconocido: " + str(nombre))
    return MODELOS[nombre](**hiperparametros)
