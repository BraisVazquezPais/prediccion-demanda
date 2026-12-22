# Informe de pruebas

Historia de usuario #8, sprint Práctica 5. Grupo C: Brais Vázquez País, Jesús Cacheda Fernández, Martín Pintos Gutiérrez y Sergio Sande Cendán.

Este informe recoge los resultados de las pruebas descritas en el [plan de pruebas](plan_pruebas.md) antes de publicar la release v1.0.

## 1. Resumen

| Tipo de prueba | Pruebas | Resultado |
|---|---|---|
| Unitarias (pytest) | 45 | 45 correctas |
| Funcionales automatizadas (pytest) | 70 | 70 correctas |
| Manuales de la aplicación | 22 | 22 correctas |
| Fallos encontrados | 8 (F1 a F8) | 8 corregidos |

## 2. Pruebas automatizadas

Última ejecución, después de corregir todos los fallos:

- **Dónde:** GitHub Actions, workflow [CI - Pruebas con pytest](https://github.com/BraisVazquezPais/prediccion-demanda/actions/workflows/ci.yml), ejecución #23, lanzada a mano sobre `main` (commit `e28d93d`).
- **Cuándo:** 22/12/2026 a las 19:20.
- **Entorno:** Ubuntu, Python 3.12.16 y pytest 9.2.0.
- **Resultado:** los tres jobs (compilación, pruebas unitarias y pruebas funcionales) en verde en 1 min 22 s. No queda ninguna prueba marcada como fallo conocido (`xfail`).

| Pruebas unitarias | Nº | | Pruebas funcionales | Nº |
|---|---|---|---|---|
| `test_importacion.py` | 10 | | `test_arranque.py` | 1 |
| `test_preprocesado.py` | 10 | | `test_carga_datos.py` | 13 |
| `test_modelos.py` | 9 | | `test_preprocesado_datos.py` | 14 |
| `test_persistencia.py` | 6 | | `test_modelos_predicciones.py` | 15 |
| `test_separacion.py` | 6 | | `test_guardado_carga.py` | 9 |
| `test_optimizador.py` | 2 | | `test_optimizador_modelo.py` | 9 |
| `test_avisos_pandas.py` | 2 | | `test_consola.py` | 9 |
| **Total** | **45** | | **Total** | **70** |

Los 62 casos del plan (CP-01 a CP-62) son 69 pruebas, porque algunos se repiten con varios valores. La que falta hasta 70 es la de arranque.

### Cobertura de las pruebas funcionales

| Módulo | Cobertura |
|---|---|
| `caracteristicas.py`, `persistencia.py`, `separacion.py` | 100 % |
| `optimizador.py` | 98 % |
| `modelos.py` | 97 % |
| `evaluacion.py` | 96 % |
| `preprocesado.py` | 95 % |
| `consola.py` | 93 % |
| `importacion.py` | 85 % |
| `interfaz.py`, `pestana_demanda.py`, `pestana_optimizador.py`, `graficas.py` | 0 % (se prueban a mano) |

En total es un 51 %. Sin contar los cuatro módulos de la interfaz gráfica, que no se pueden probar en GitHub Actions, es un 95 %.

## 3. Pruebas manuales

Hechas el 22/12/2026 con los CSV del campus, en Windows (Jesús y Martín), en macOS (Brais) y en Linux con Python 3.12 (Sergio).

| ID | Responsable | Prueba | Resultado obtenido | |
|---|---|---|---|---|
| PM-01 | Sergio | Abrir `Dataset_Prevision_Demanda.csv` | Vista previa con las primeras filas (Hora, Real, Prevista y Programada). Hora y Real salen ya elegidas | OK |
| PM-02 | Sergio | Importar los datos | «Datos importados correctamente. No hay valores inexistentes»: 114048 pasos de 5 minutos (01/01/2025 - 31/01/2026) | OK |
| PM-03 | Sergio | Abrir una imagen en vez de un CSV | «Archivo corrupto: no se puede leer como texto». Se mantienen los datos anteriores y la aplicación sigue funcionando | OK |
| PM-04 | Sergio | Elegir la misma columna en los dos desplegables | «La columna de tiempo y la de valores tienen que ser distintas» | OK |
| PM-05 | Sergio | Preprocesar con la media, ventana 12 y paso de 1 hora | «Preprocesado completado con éxito: 9336 filas listas para crear modelos» | OK |
| PM-06 | Sergio | Escribir `abc` en la ventana | «El tamaño de la ventana tiene que ser un número entero. Modifica las opciones y vuelve a intentarlo». Con 12 funciona | OK |
| PM-07 | Sergio | Contestar «No» al confirmar el preprocesado | No cambia nada: el botón Separar sigue desactivado | OK |
| PM-08 | Jesús | Separar con 30 días | «Separación realizada correctamente»: 8616 filas de entrenamiento y 720 de test | OK |
| PM-09 | Jesús | Separar con `treinta` y con `5000` | «Los días tienen que ser un número entero» y «No hay datos suficientes: el dataset abarca 388 días y la ventana de test es de 5000» | OK |
| PM-10 | Jesús | Ver las gráficas de demanda | Se dibujan las cuatro vistas y el zoom amplía la zona elegida | OK |
| PM-11 | Martín | Crear un modelo de regresión lineal | «Modelo creado correctamente» y la gráfica con la predicción y los puntos observados. Test: MAE 1125.5, RMSE 1926.2 y MAPE 3.39 % | OK |
| PM-12 | Martín | Crear Gradient boosting e Ingenuo semanal | Se crean los dos con su gráfica. Test: Gradient boosting, MAE 1345.6, RMSE 2195.9 y MAPE 4.00 %; Ingenuo semanal, MAE 1798.2, RMSE 3148.6 y MAPE 5.23 % | OK |
| PM-13 | Martín | Ver descripción, método y métrica general | Se abren las tres ventanas: variable Real y paso 1h, método Ridge de scikit-learn con alpha 1.0, y métricas de entrenamiento y test | OK |
| PM-14 | Martín | Guardar el modelo | «Modelo guardado en modelo.joblib» y el archivo existe | OK |
| PM-15 | Martín | Cargar el modelo guardado | «Modelo cargado correctamente» con el método, los hiperparámetros y las métricas, también en la terminal. Se redibuja la gráfica | OK |
| PM-16 | Martín | Cargar un CSV como si fuera un modelo | «Archivo inválido o corrupto: no contiene un modelo que se pueda cargar». Se mantiene el modelo anterior | OK |
| PM-17 | Brais | Abrir la aplicación sin modelo | Optimizador sale en gris y se activa al crear un modelo | OK |
| PM-18 | Brais | Optimizar sin elegir dataset | «Elige el dataset actualizado con los nuevos datos» | OK |
| PM-19 | Brais | Optimizar con `Dataset_Optimizacion_Demanda.csv` | 9 incrementos, alpha = 0.1. Métrica general: MAE 717.2, RMSE 967.7 y MAPE 2.21 % | OK |
| PM-20 | Brais | Optimizar con un entrenamiento inicial de 5000 días | «No hay datos suficientes para una separación inicial: hacen falta 5014 días y el dataset abarca 388». Después se puede volver a optimizar | OK |
| PM-21 | Brais | Guardar y cargar el modelo optimizado | Se carga con alpha = 0.1, el mismo que dio la optimización | OK |
| PM-22 | Jesús | Todo el proceso desde la consola | Se completa. Regresión lineal: MAE 1125.5, RMSE 1926.2 y MAPE 3.39 % en test. El modelo se guarda y se carga con las mismas métricas | OK |

## 4. Fallos encontrados y corregidos

| Fallo | Qué pasaba | Lo encontró | Issue | Corrección |
|---|---|---|---|---|
| F1 | Las fechas `dd/mm/aaaa` se leían como `mm/dd/aaaa`: 20 días de datos se convertían en 11 meses | Sergio (CP-04) | #65 | PR #22 |
| F2 | No se aceptaban decimales con coma | Sergio (CP-05) | #66 | PR #22 |
| F3 | Se aceptaba un valor constante infinito o `nan` | Sergio (CP-23) | #67 | PR #22 |
| F4 | Cambiar el paso temporal con un solo dato daba un `IndexError` | Sergio (CP-25) | #68 | PR #22 |
| F5 | Con menos de 8 días de datos, el optimizador no terminaba | Brais (CP-52 y CP-53) | #64 | PR #23 |
| F6 | Con menos de 8 días, la consola decía que el preprocesado había ido bien con 0 filas | Jesús (CP-62) | #62 | PR #21 |
| F7 | No se comprobaban los datos al predecir ni al calcular las métricas | Martín (CP-33 a CP-38) | #51 | PR #18 |
| F8 | Aviso de pandas al rellenar con la media o la mediana, que en una versión futura sería un error | Jesús, al ejecutar las pruebas con pandas 3.1 | #63 | PR #24 |

Los números de Issue son los de Taiga y los de PR, los de GitHub.

### Lo que aportó la integración continua

- **F1 a F4:** la primera versión de las pruebas de la PR #20 puso el CI en rojo (ejecución #10: 6 pruebas fallidas). Los fallos se registraron en Taiga, las pruebas se marcaron como fallos conocidos y se quitó la marca al corregirlos.
- **F5:** en local daba un error a los pocos segundos, pero en GitHub Actions el job de la PR #19 se quedó colgado y hubo que cancelarlo a los 25 minutos (ejecución #7). Así vimos que era más grave de lo que parecía.

## 5. Conclusión

Se cumplen los criterios del plan de pruebas para publicar la release: todas las pruebas automatizadas pasan en GitHub Actions sin ningún `xfail`, las 22 pruebas manuales son correctas y los 8 fallos encontrados están corregidos. **La versión v1.0 se puede publicar.**
