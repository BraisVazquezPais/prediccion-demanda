# Investigación: librerías y métodos para modelos de series temporales

Historia #2 · Responsable: Martín Pintos Gutiérrez

## Librerías analizadas

| Librería | Para qué sirve | Ventajas | Desventajas |
|---|---|---|---|
| **pandas** | Leer CSV, manejar fechas, remuestrear, ventanas móviles | Índices temporales, `resample`, `rolling`, lectura eficiente de CSV grandes | No trae modelos predictivos |
| **scikit-learn** | Modelos de aprendizaje automático (regresión, árboles, boosting…) | API sencilla y común a todos los modelos (`fit` / `predict`), muy documentada, rápida | No está pensada para series temporales: hay que crear a mano las características de tiempo y los retardos |
| **statsmodels** | Modelos estadísticos clásicos (ARIMA, SARIMA, suavizado exponencial, Holt-Winters) | Modelos específicos para series temporales, intervalos de confianza | Más lenta con muchos datos (200.000 filas cada 5 min), API menos uniforme, más difícil de ajustar |

**Elección:** usamos **pandas** para los datos y **scikit-learn** para los modelos. Con datos cada 5 minutos o cada hora y estacionalidades diaria y semanal, los modelos estacionales de statsmodels son lentos de entrenar, mientras que scikit-learn entrena en menos de un segundo si se le dan buenas características.

## Métodos estudiados

- **Regresión:** se predice la demanda a partir de características derivadas del tiempo. Es simple y rápida.
- **Suavizado (SMA, SES, DES, TES/Holt-Winters):** medias ponderadas de los valores pasados. Funciona bien con series sin estacionalidades complejas.
- **ARIMA:** combina autorregresión, diferenciación y medias móviles. Necesita que la serie sea estacionaria, o diferenciarla.
- **Árboles y boosting:** captan relaciones no lineales (por ejemplo, que la hora punta cambie en fin de semana).

## Características usadas (ingeniería de características)

- **De paso temporal:** hora, día de la semana, hora de la semana (0–167) y mes.
- **De retardo:** demanda del mismo instante 1 día antes (`retardo_1d`) y 7 días antes (`retardo_7d`).

Como los retardos mínimos son de 1 día, el modelo puede predecir con hasta 24 h de antelación.

**Problema encontrado:** al principio usamos también un contador de pasos `t` para modelar la tendencia. En regresión lineal, la tendencia se extrapolaba mal fuera del periodo de entrenamiento y el MAPE subía al 11 %. Lo quitamos y juntamos la hora y el día de la semana en una sola variable, `hora_semana`, y el error bajó al 2–3 %.

## Modelos implementados

| Modelo | Librería | Hiperparámetros |
|---|---|---|
| Ingenuo semanal (referencia) | pandas | — |
| Regresión lineal Ridge | scikit-learn | `alpha` (regularización) |
| Gradient boosting (HistGradientBoosting) | scikit-learn | `max_iter`, `learning_rate`, `max_depth` |

## Métricas

- **MAE:** error medio absoluto en MW. Fácil de interpretar.
- **RMSE:** raíz del error cuadrático medio. Penaliza más los errores grandes.
- **MAPE:** error porcentual medio. Permite comparar con el objetivo de la visión del producto (1,5–2 %).

## Resultados de las pruebas de concepto

Dataset de previsión (enero 2025 – enero 2026), paso de 1 hora, test con los últimos 30 días:

| Modelo | MAPE entrenamiento | MAPE test |
|---|---|---|
| Ingenuo semanal | — | ≈5 % |
| Regresión lineal | ≈2,9 % | ≈3,3 % |
| Gradient boosting | ≈2,0 % | ≈4,0 % |

En este caso el test cae en las fiestas de Navidad y enero, que son difíciles de predecir. Con el dataset de optimización (test en noviembre de 2026), los dos modelos bajan a ≈2,2 %.
