# Investigación: guardar y cargar modelos (pickle y joblib)

Historia #3 · Responsable: Jesús Cacheda Fernández

## Métodos analizados

| | **pickle** | **joblib** |
|---|---|---|
| Qué es | Módulo de la librería estándar de Python | Librería externa (se instala con scikit-learn) |
| Uso | `pickle.dump(obj, f)` / `pickle.load(f)` | `joblib.dump(obj, ruta)` / `joblib.load(ruta)` |
| Ventajas | No necesita instalar nada; sirve para cualquier objeto de Python | Más eficiente con objetos que contienen arrays grandes de NumPy (como los modelos de scikit-learn); permite comprimir |
| Desventajas | Más lento y ocupa más con arrays grandes | Una dependencia más |
| Seguridad | **Cargar un fichero de origen desconocido puede ejecutar código**: solo se deben cargar modelos propios | Igual que pickle, porque lo usa por debajo |
| Compatibilidad | El modelo se tiene que cargar con versiones compatibles de Python y scikit-learn | Igual |

## Decisión

La aplicación permite los dos métodos, según la extensión del fichero:
- `.joblib` (opción por defecto, recomendada por scikit-learn);
- `.pkl` (pickle).

## Qué se guarda

No se guarda solo el modelo, sino un diccionario con toda su información, para poder mostrarla al cargarlo:

- `modelo`: el objeto entrenado
- `metodo` y `descripcion`
- `hiperparametros`
- `metricas` (entrenamiento y test, o la métrica general si es un modelo optimizado)
- `variable` observada y `paso` temporal
- `preprocesado` usado, para que el optimizador pueda repetirlo con datos nuevos
- `fecha` de guardado

## Control de errores al cargar

| Situación | Mensaje |
|---|---|
| El fichero no existe | "El archivo … no existe" |
| Fichero dañado o de otro tipo | "Archivo inválido o corrupto: no contiene un modelo que se pueda cargar" |
| Fichero pickle válido pero que no es de la aplicación | "Archivo inválido: no es un modelo guardado con esta aplicación" |

En ningún caso se cierra la aplicación. Al cargar un modelo correctamente se muestra su información por la consola y una ventana de confirmación en la interfaz.

## Prueba

`tests/test_persistencia.py` guarda y carga un modelo con las dos extensiones y comprueba que las predicciones son idénticas. También prueba ficheros corruptos, ficheros de otra aplicación y ficheros que no existen.
