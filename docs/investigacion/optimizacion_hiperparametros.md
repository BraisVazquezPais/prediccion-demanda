# Investigación: optimización de hiperparámetros

Historia #6 · Responsable: Brais Vázquez País

## Por qué es importante

Los **hiperparámetros** son opciones del modelo que no se aprenden de los datos, sino que se fijan antes de entrenar. Por ejemplo, la regularización `alpha` de Ridge o la profundidad de los árboles en gradient boosting.

- Si son demasiado simples, el modelo **no aprende** los patrones (subajuste).
- Si son demasiado complejos, **memoriza** los datos de entrenamiento y falla con datos nuevos (sobreajuste).
- Un buen ajuste puede mejorar el error más que cambiar de algoritmo.

Por eso se eligen comparando el error en un conjunto de **validación**, distinto del de test. Si se eligieran mirando el test, la métrica final sería demasiado optimista.

## Métodos

| Método | Cómo funciona | Ventajas | Desventajas |
|---|---|---|---|
| **Grid Search** (rejilla) | Prueba todas las combinaciones de una lista de valores | Simple, reproducible, encuentra el mejor dentro de la rejilla | El coste crece multiplicando: 3 parámetros × 3 valores = 27 entrenamientos por ventana |
| **Random Search** | Prueba combinaciones al azar dentro de unos rangos | Con el mismo presupuesto suele encontrar buenas zonas antes que la rejilla | Resultados que dependen del azar, puede saltarse el óptimo |
| **Optimización bayesiana** | Construye un modelo del error y elige la siguiente combinación más prometedora (Optuna, scikit-optimize) | Necesita muchas menos pruebas | Más compleja, otra librería, difícil de paralelizar |

## Validación en series temporales

No se puede usar validación cruzada aleatoria (`KFold`), porque mezclaría datos futuros en el entrenamiento. Usamos **validación cruzada con ventanas incrementales**:

```
incremento 1: [ entrenamiento ........ ][ validación ][ test ]
incremento 2: [ entrenamiento ............... ][ validación ][ test ]
incremento 3: [ entrenamiento ...................... ][ validación ][ test ]
```

- El entrenamiento empieza con un tamaño inicial (por ejemplo, 180 días) y crece en cada incremento (por ejemplo, 60 días).
- La validación y el test son ventanas fijas justo después (por ejemplo, 7 días cada una).

## Implementación

Método elegido: **Grid Search**, porque las rejillas son pequeñas y así el resultado es reproducible.

1. Para cada combinación de la rejilla, se entrena en el conjunto de entrenamiento de cada incremento y se mide el MAPE en su validación. Se hace la media de todos los incrementos.
2. Se elige la combinación con menor MAPE medio en validación.
3. **Métrica general:** con los hiperparámetros elegidos, en cada incremento se entrena con entrenamiento + validación y se evalúa en test. La métrica general es la media de todos los incrementos.
4. El modelo final se entrena con todos los datos y se puede guardar.

| Modelo | Rejilla |
|---|---|
| Ridge | `alpha` ∈ {0.1, 1, 10, 100} |
| Gradient boosting | `max_iter` ∈ {100, 200}, `learning_rate` ∈ {0.05, 0.1} (`max_depth` = 8) |

**Problema encontrado:** con incrementos de 30 días (17 incrementos) y una rejilla de 8 combinaciones, la optimización de gradient boosting tardaba unos 4 minutos. Se redujo la rejilla a 4 combinaciones (la profundidad apenas cambiaba el error: 3,23–3,27 %) y el incremento por defecto a 60 días (9 incrementos). Ahora tarda alrededor de 1 minuto.
