# Plan de pruebas

Historia de usuario #8: *Plan de pruebas funcionales y pruebas automatizadas* (sprint Práctica 5).

## 1. Objetivo

Comprobar antes de la *release* que todas las funcionalidades de la aplicación funcionan bien y sin errores importantes, tanto cuando el usuario hace las cosas bien como cuando se equivoca. Además, las pruebas se ejecutan solas en GitHub Actions cada vez que cambia el código, para que no se rompa nada sin darnos cuenta.

## 2. Funcionalidades clave

Hemos revisado las historias de usuario #1 a #7 y estas son las funcionalidades que hay que probar:

| ID | Funcionalidad | Historia | Módulos |
|---|---|---|---|
| FC-1 | Carga de datos desde CSV | #2 | `importacion.py` |
| FC-2 | Preprocesado: eliminar valores inexistentes, rellenar con media, mediana o constante, cambiar el paso temporal | #2 | `preprocesado.py` |
| FC-3 | Creación de modelos, métricas y datos de la gráfica de predicción | #2, #4 | `caracteristicas.py`, `separacion.py`, `modelos.py`, `evaluacion.py` |
| FC-4 | Predicciones con un modelo creado o cargado | #3, #4 | `evaluacion.py`, `persistencia.py` |
| FC-5 | Guardado del modelo en disco y recuperación | #3 | `persistencia.py` |
| FC-6 | Optimización del modelo con un dataset actualizado y ventanas incrementales | #6 | `separacion.py`, `optimizador.py` |
| FC-7 | Uso completo desde el menú de consola | #2 | `consola.py` |
| FC-8 | Interfaz gráfica (pestañas Datos, Demanda, Modelo y Optimizador) | #2, #4, #5, #6 | `interfaz.py`, `pestana_*.py` |

## 3. Tipos de pruebas

| Tipo | Qué prueba | Cómo | Dónde |
|---|---|---|---|
| Unitarias | Cada función por separado (las 43 de la Práctica 4) | pytest | `tests/unitarias/` |
| Funcionales automatizadas | Los pasos que hace el usuario de principio a fin, con casos positivos y negativos | pytest, con el marcador `funcional` | `tests/funcionales/` |
| Funcionales manuales | La interfaz gráfica, que no se puede probar en GitHub Actions | A mano, siguiendo la tabla del apartado 6 | En el ordenador de cada uno |
| Integración continua | Que el proyecto se instala, compila y pasa todas las pruebas | GitHub Actions | `.github/workflows/ci.yml` |

Las pruebas funcionales automatizadas generan sus propios CSV de prueba en una carpeta temporal (45 días de datos cada 5 minutos con las columnas `Hora, Real, Prevista, Programada`, igual que los del campus), así que no dependen de ficheros que no están en el repositorio.

## 4. Entorno

- Python 3.12 en GitHub Actions (`ubuntu-latest`) y Python 3.10 o superior en nuestros ordenadores (Windows y macOS).
- Dependencias de `requirements.txt`, incluidos `pytest`, `pytest-cov` y `pytest-html`.
- Para las pruebas manuales: `Dataset_Prevision_Demanda.csv` y `Dataset_Optimizacion_Demanda.csv` del campus, guardados en `datos/`.

Comandos:

```bash
python -m pytest                      # todas
python -m pytest -m "not funcional"   # solo unitarias
python -m pytest -m funcional -v      # solo funcionales
python -m pytest --cov=src --html=informes/informe.html --self-contained-html
```

## 5. Casos de prueba automatizados

Positivo (+): el usuario hace las cosas bien. Negativo (−): el usuario se equivoca o los datos están mal, y la aplicación tiene que avisar con un mensaje claro en lugar de fallar.

### FC-1 Carga de datos (`test_carga_datos.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-01 | + | Abre un CSV válido | Ve las columnas `Hora, Real, Prevista, Programada` y las 10 primeras filas |
| CP-02 | + | Importa `Hora` como tiempo y `Real` como valor | Serie de 45 días con paso de 5 minutos y aviso de 3 valores inexistentes |
| CP-03 | + | Importa un CSV separado por `;` | Se detecta el separador y se importa entero |
| CP-04 | + | Importa un CSV con fechas `dd/mm/aaaa` | Las fechas son las correctas (del 1 al 20 de enero) |
| CP-05 | + | Importa un CSV con decimales con coma (`25000,5`) | Los valores se leen como números |
| CP-06 | − | Abre un archivo vacío | Error «el archivo está vacío» |
| CP-07 | − | Abre una imagen en vez de un CSV | Error controlado |
| CP-08 | − | Abre un archivo que no existe | Error «No se puede abrir el archivo» |
| CP-09 | − | Elige una columna que no está en el archivo | Error «La tabla no existe» |
| CP-10 | − | Elige como tiempo una columna sin fechas | Error «no contiene fechas válidas» |
| CP-11 | − | Elige como valor una columna de texto | Error «no contiene números» |
| CP-12 | − | Elige la misma columna para tiempo y valor | Error «tienen que ser distintas» |
| CP-13 | − | Importa un CSV con una sola fila | Error «No hay suficientes filas para calcular el paso temporal» |

### FC-2 Preprocesado (`test_preprocesado_datos.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-14 | + | Elige «Eliminar filas» | No quedan valores inexistentes y hay 3 filas menos |
| CP-15 | + | Elige «Media de una ventana» de 12 | Se rellenan los huecos con un valor entre sus vecinos |
| CP-16 | + | Elige «Mediana de una ventana» de 12 | Se rellenan con la mediana de la ventana |
| CP-17 | + | Elige «Valor constante» 30000 | Los huecos valen 30000 |
| CP-18 | + | Cambia el paso temporal a 1 hora | 45 × 24 filas con la media de cada hora |
| CP-19 | − | Escribe una ventana que no es un número | Error «número entero» |
| CP-20 | − | Escribe una ventana de 0 | Error «mayor que cero» |
| CP-21 | − | Usa una ventana demasiado pequeña para un hueco grande | Error «Quedan N valores sin rellenar» |
| CP-22 | − | Escribe una constante que no es un número | Error «tiene que ser un número» |
| CP-23 | − | Escribe una constante `inf`, `-inf` o `nan` | Error «tiene que ser un número finito» |
| CP-24 | − | Pide un paso menor que el de los datos | Error «menor que el de los datos» |
| CP-25 | − | Cambia el paso cuando solo queda un dato | Error «al menos dos datos» |

### FC-3 y FC-4 Modelos y predicciones (`test_modelos_predicciones.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-26 | + | Crea cada uno de los tres modelos | Métricas MAE, RMSE y MAPE de entrenamiento y test, MAPE de test menor del 5 % |
| CP-27 | + | Mira la gráfica del modelo | Hay una predicción para cada observación de test, sin huecos |
| CP-28 | + | Mira el texto de las métricas | Formato `MAE: … RMSE: … MAPE: … %` |
| CP-29 | + | Predice con un modelo recién creado | Una predicción por fila y MAPE menor del 5 % |
| CP-30 | + | Guarda el modelo, lo carga y predice | Las predicciones son iguales a las del modelo original |
| CP-31 | − | Pide un modelo que no existe | Error «Modelo desconocido» |
| CP-32 | − | Pone un hiperparámetro que no existe | Error «Hiperparámetro desconocido» |
| CP-33 | − | Predice con un modelo sin entrenar | Error «El modelo no está entrenado» |
| CP-34 | − | Predice con datos que tienen huecos | Error «valores inexistentes» |
| CP-35 | − | Predice con datos a los que les falta una columna | Error que dice qué columna falta |
| CP-36 | − | Predice sin datos | Error «el conjunto de datos está vacío» |
| CP-37 | − | Calcula métricas con distinto número de datos | Error «no tienen el mismo número de datos» |
| CP-38 | − | Calcula métricas con una predicción vacía | Error «valores no válidos» |

### FC-5 Guardado y carga (`test_guardado_carga.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-39 | + | Guarda el modelo en `.joblib` y en `.pkl` y lo vuelve a cargar | Mismo método, hiperparámetros y métricas |
| CP-40 | + | Carga un modelo guardado | Recuerda el preprocesado, el paso, la variable y la columna de tiempo |
| CP-41 | + | Carga un modelo y mira la consola | Sale «Modelo cargado correctamente» con método, hiperparámetros y métricas |
| CP-42 | − | Carga un archivo que no existe | Error «no existe» |
| CP-43 | − | Carga un archivo corrupto | Error «Archivo inválido o corrupto» |
| CP-44 | − | Carga un CSV como si fuera un modelo | Error controlado |
| CP-45 | − | Carga un archivo de otra aplicación | Error «no es un modelo guardado con esta aplicación» |
| CP-46 | − | Guarda en una carpeta que no existe | Error «No se puede escribir» |

### FC-6 Optimizador (`test_optimizador_modelo.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-47 | + | Optimiza el modelo con un dataset de 60 días y ventanas 20/7/7/7 | Al menos 3 incrementos, hiperparámetros de la rejilla y MAPE general menor del 5 % |
| CP-48 | + | Mira el progreso mientras optimiza | Mensajes «Combinación 1 de 4…» y «Calculando la métrica general…» |
| CP-49 | + | Guarda el modelo optimizado y lo carga | Conserva los hiperparámetros optimizados |
| CP-50 | − | Pone ventanas más grandes que el dataset | Error «No hay datos suficientes» |
| CP-51 | − | Pone una ventana de 0 o negativa | Error «mayores que cero» |
| CP-52 | − | Optimiza con un dataset de menos de 8 días | Error «menos de 8 días» enseguida |
| CP-53 | − | Separa un dataset de menos de 8 días | Error «menos de 8 días» |

### FC-7 Consola (`test_consola.py`)

| ID | Tipo | Acción del usuario | Resultado esperado |
|---|---|---|---|
| CP-54 | + | Importa, preprocesa, separa, crea, guarda y carga un modelo desde el menú | Todos los mensajes de éxito y el archivo del modelo creado |
| CP-55 | − | Escribe opciones del menú que no existen | «Opción no válida» |
| CP-56 | − | Hace los pasos en un orden incorrecto | Le dice qué tiene que hacer primero |
| CP-57 | − | Importa un fichero que no existe | «ERROR: No se puede abrir el archivo» |
| CP-58 | − | Escribe una ventana no válida y luego una buena | Error, «vuelve a intentarlo» y después éxito |
| CP-59 | − | No confirma el preprocesado | No se aplica |
| CP-60 | − | Escribe días de test no válidos o demasiados | Mensajes de error y no se separa |
| CP-61 | − | Carga un modelo que no existe | «ERROR: El archivo … no existe» |
| CP-62 | − | Usa un dataset de menos de 8 días | Error «hacen falta al menos 8 días», no un mensaje de éxito |

Además, `test_arranque.py` comprueba que la aplicación arranca y muestra el menú.

## 6. Pruebas manuales de la interfaz gráfica

Se hacen con `python main.py` y los CSV del campus. Cada uno ejecuta las suyas y apunta el resultado en la página de la Wiki de Taiga **«Pruebas manuales»** (resultado obtenido, OK o fallo, y captura si falla).

| ID | Responsable | Pasos | Resultado esperado |
|---|---|---|---|
| PM-01 | Sergio | Datos → Abrir CSV… → `Dataset_Prevision_Demanda.csv` | Vista previa con las primeras filas; `Hora` y `Real` elegidas |
| PM-02 | Sergio | Importar | Mensaje con el número de pasos, fechas y valores inexistentes |
| PM-03 | Sergio | Abrir CSV… con una imagen o un `.txt` vacío | Mensaje de error y la aplicación sigue funcionando |
| PM-04 | Sergio | Elegir la misma columna en los dos desplegables e Importar | Mensaje de error |
| PM-05 | Sergio | Preprocesado «Media de una ventana», ventana 12, paso 1 hora → Sí | Mensaje de éxito con el número de filas |
| PM-06 | Sergio | Ventana `abc` → Aplicar preprocesado | Error que pide modificar las opciones; luego con 12 funciona |
| PM-07 | Sergio | Aplicar preprocesado → No | No cambia nada |
| PM-08 | Jesús | Separar con 30 días | Mensaje con las filas de entrenamiento y test |
| PM-09 | Jesús | Separar con `treinta` y con `5000` | Mensajes de error |
| PM-10 | Jesús | Demanda → cada vista (media diaria, última semana, último mes, serie completa) → Mostrar | Se dibuja cada gráfica y funciona el zoom |
| PM-11 | Martín | Modelo → Regresión lineal → Crear modelo | Gráfica con la curva predicha y los puntos observados; mensaje con las métricas |
| PM-12 | Martín | Crear Gradient boosting e Ingenuo semanal | Igual que PM-11 |
| PM-13 | Martín | Descripción del modelo, Método e hiperparámetros, Métrica general | Se abren las tres ventanas con su información |
| PM-14 | Martín | Guardar modelo… → `modelo.joblib` | Mensaje de guardado y el archivo existe |
| PM-15 | Martín | Cargar modelo… → el archivo anterior | Información en la ventana y en la terminal; se redibuja la gráfica |
| PM-16 | Martín | Cargar modelo… → un CSV | Mensaje de error |
| PM-17 | Brais | Abrir la aplicación sin modelo | La pestaña Optimizador está desactivada; con un modelo se activa |
| PM-18 | Brais | Optimizar modelo sin elegir dataset | Aviso «Falta el dataset» |
| PM-19 | Brais | Elegir `Dataset_Optimizacion_Demanda.csv` con las ventanas por defecto → Optimizar | Tabla de incrementos, progreso, resultados y métrica general |
| PM-20 | Brais | Ventanas demasiado grandes (inicial 5000) → Optimizar | Mensaje de error y el botón se vuelve a activar |
| PM-21 | Brais | Guardar modelo optimizado… y cargarlo en la pestaña Modelo | Se carga con los hiperparámetros optimizados |
| PM-22 | Jesús | `python main.py --consola` y hacer todo el proceso | Todos los pasos funcionan |

## 7. Integración continua

El workflow `.github/workflows/ci.yml` se ejecuta:

- con cada *push* a `main` y con cada *pull request* a `main` que cambie `src/`, `tests/`, `requirements.txt`, `pyproject.toml` o el propio workflow;
- a mano desde la pestaña *Actions* (`workflow_dispatch`), que usaremos para la ronda final.

Tiene tres *jobs*: `compilacion` (instala dependencias, compila `src/` y comprueba que se importan los módulos), y después, en paralelo, `pruebas-unitarias` y `pruebas-funcionales`. Cada uno de estos dos guarda como artefacto un informe HTML y un XML con los resultados y la cobertura.

## 8. Registro de fallos

Cuando una prueba encuentra un fallo:

1. Se crea un *Issue* en Taiga con un identificador (F1, F2…), los pasos para reproducirlo, lo que pasa y lo que debería pasar.
2. La prueba se marca con `@pytest.mark.xfail(strict=True, reason="Fn: …")` para que el fallo quede documentado sin bloquear `main`.
3. Quien lo corrige quita el `xfail` en la misma *pull request* que el arreglo. Como es `strict`, si alguien quita el arreglo la prueba vuelve a fallar.

## 9. Criterios para hacer la release

- Todas las pruebas automatizadas pasan en GitHub Actions, sin ningún `xfail`.
- Todas las pruebas manuales están en OK.
- Todos los *Issues* de Taiga están cerrados.
- Se hace una última ejecución del workflow a mano sobre `main` y su informe se guarda en el informe de pruebas (`docs/informe_pruebas.md`).
