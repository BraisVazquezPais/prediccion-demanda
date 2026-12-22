# Previsión de demanda eléctrica

![CI - Pruebas con pytest](https://github.com/BraisVazquezPais/prediccion-demanda/actions/workflows/ci.yml/badge.svg)

Aplicación de escritorio en Python para importar datos de demanda eléctrica, preprocesarlos y crear, evaluar, visualizar, guardar y optimizar modelos predictivos de series temporales.

Proyecto de la asignatura Ingeniería de Software (Grado en Inteligencia Artificial, USC), desarrollado con Scrum. Grupo C: Jesús Cacheda Fernández (Scrum Master), Brais Vázquez País, Martín Pintos Gutiérrez y Sergio Sande Cendán.

## 1. Instalación y ejecución

### Requisitos

- Python 3.10 o superior, con Tkinter. Tkinter viene incluido en el instalador oficial de Windows y macOS; en Ubuntu/Debian se instala con `sudo apt install python3-tk`.
- Git

### Pasos

```bash
git clone https://github.com/BraisVazquezPais/prediccion-demanda.git
cd prediccion-demanda
python -m venv .venv
```

Activar el entorno virtual:

- Windows: `.venv\Scripts\activate`
- Linux / macOS: `source .venv/bin/activate`

Instalar dependencias y ejecutar:

```bash
pip install -r requirements.txt
python main.py
```

Para usar el menú de texto en la consola en lugar de la interfaz gráfica:

```bash
python main.py --consola
```

### Datos

Los CSV del campus virtual (`Dataset_Prevision_Demanda.csv` y `Dataset_Optimizacion_Demanda.csv`) no se suben al repositorio. Se pueden guardar en la carpeta `datos/`.

La aplicación acepta cualquier CSV con encabezado, una columna de fechas y una columna numérica. El separador (`,`, `;`, tabulador o `|`) se detecta automáticamente.

### Pruebas

```bash
python -m pytest                      # todas las pruebas
python -m pytest -m "not funcional"   # solo las unitarias
python -m pytest -m funcional -v      # solo las funcionales
python -m pytest --cov=src --cov-report=term-missing --html=informes/informe.html --self-contained-html
```

- `tests/unitarias/`: pruebas de cada función por separado.
- `tests/funcionales/`: pruebas que siguen los pasos del usuario de principio a fin, con casos positivos y negativos. Generan sus propios CSV de prueba, así que no necesitan los datos del campus.

El plan de pruebas completo (casos automatizados y pruebas manuales de la interfaz) está en [`docs/plan_pruebas.md`](docs/plan_pruebas.md).

### Integración continua

Cada *push* o *pull request* a `main` que cambie `src/`, `tests/`, `requirements.txt`, `pyproject.toml` o el workflow lanza `.github/workflows/ci.yml` en GitHub Actions. También se puede lanzar a mano desde la pestaña **Actions → CI - Pruebas con pytest → Run workflow**.

```mermaid
flowchart LR
    A[push o pull request a main<br>cambios en src/ o tests/] --> B[Instalación y compilación<br>pip install + compileall + imports]
    B --> C[Pruebas unitarias<br>pytest -m not funcional]
    B --> D[Pruebas funcionales<br>pytest -m funcional]
    C --> E[Informe HTML, XML y cobertura<br>como artefacto]
    D --> F[Informe HTML, XML y cobertura<br>como artefacto]
```

Los informes se descargan desde la ejecución del workflow, en **Artifacts**.

## 2. Manual de usuario

La ventana tiene cuatro pestañas que se usan en orden.

### 2.1 Pestaña «Datos»

1. **Abrir CSV…**: elige el fichero. Se muestran sus primeras filas para comprobar que se ha leído bien.
2. Elige la **columna de tiempo** (entrada) y la **columna a predecir** (salida) y pulsa **Importar**. Si hay valores inexistentes, la aplicación avisa de cuántos son.
3. **Preprocesado**: elige qué hacer con los valores inexistentes:
   - eliminar las filas;
   - rellenar con la media de una ventana;
   - rellenar con la mediana de una ventana;
   - rellenar con un valor constante.
   
   Elige también el **paso temporal** (5 minutos, 15 minutos o 1 hora) y pulsa **Aplicar preprocesado**. La aplicación pide confirmación y muestra un mensaje de éxito o de error.
4. **Separación**: indica los días del conjunto de test (por defecto, el último mes) y pulsa **Separar**. Se muestran las filas de entrenamiento y de test.

![Pestaña de datos](docs/capturas/datos.png)

### 2.2 Pestaña «Demanda»

Muestra la serie de demanda (datos importados o preprocesados) como media diaria, última semana, último mes o serie completa. Debajo se puede usar la barra de zoom.

![Pestaña de demanda](docs/capturas/demanda.png)

### 2.3 Pestaña «Modelo»

1. Elige el método y pulsa **Crear modelo**. El modelo se entrena solo con el conjunto de entrenamiento y se evalúa con el de test.
2. La gráfica muestra la **curva de demanda predicha** y los **puntos de las observaciones** del periodo de test.
3. Los botones **Descripción del modelo**, **Método e hiperparámetros** y **Métrica general** abren ventanas con esa información.
4. **Guardar modelo…** lo guarda en un fichero (`.joblib` o `.pkl`). **Cargar modelo…** abre un modelo guardado y muestra su información en la ventana y en la consola.

![Pestaña de modelo](docs/capturas/modelo.png)

### 2.4 Pestaña «Optimizador»

Solo se activa cuando hay un modelo disponible, creado o cargado.

1. **Elegir dataset actualizado…**: el CSV con los datos nuevos.
2. Indica los tamaños de las ventanas incrementales:
   - entrenamiento inicial;
   - incremento;
   - validación;
   - test.
3. **Optimizar modelo**. La aplicación hace automáticamente estos pasos:
   1. carga y preprocesa el dataset con las mismas opciones del modelo;
   2. lo separa en incrementos de entrenamiento, validación y test, y muestra cuántos hay y sus tamaños;
   3. busca los mejores hiperparámetros (búsqueda en rejilla, validando en cada incremento);
   4. calcula la métrica general como la media del error en test de todos los incrementos.
4. Se muestran la descripción del modelo, los hiperparámetros optimizados y la métrica general. **Guardar modelo optimizado…** lo guarda en un fichero que se puede cargar desde la pestaña Modelo.

![Pestaña del optimizador](docs/capturas/optimizador.png)

## 3. Modelos disponibles

| Modelo | Librería | Hiperparámetros optimizables |
|---|---|---|
| Regresión lineal (Ridge) | scikit-learn | `alpha` |
| Gradient boosting | scikit-learn | `max_iter`, `learning_rate` |
| Ingenuo semanal (referencia) | pandas | — |

Características usadas por los modelos:
- **De paso temporal:** hora, día de la semana, hora de la semana y mes.
- **De retardo:** demanda 1 día y 7 días antes.

Métricas: MAE, RMSE y MAPE.

## 4. Arquitectura

La lógica está separada de la presentación. La interfaz gráfica y el menú de consola usan los mismos módulos.

```mermaid
flowchart LR
    GUI[interfaz.py<br>Tkinter] --> L
    CLI[consola.py<br>menú de texto] --> L
    subgraph L[Lógica]
        I[importacion] --> P[preprocesado] --> C[caracteristicas] --> S[separacion]
        S --> M[modelos] --> E[evaluacion]
        O[optimizador] --> M
        O --> S
        PE[persistencia]
    end
```

| Módulo | Responsabilidad |
|---|---|
| `importacion.py` | Detectar el formato del CSV, previsualizar, importar y convertir tipos |
| `preprocesado.py` | Detectar y tratar valores inexistentes, cambiar el paso temporal |
| `caracteristicas.py` | Crear las características de paso temporal y de retardo |
| `separacion.py` | Separación entrenamiento/test y ventanas incrementales |
| `modelos.py` | Modelos predictivos con una interfaz común (`entrenar`, `predecir`) |
| `evaluacion.py` | Métricas y evaluación |
| `optimizador.py` | Búsqueda en rejilla con validación incremental |
| `persistencia.py` | Guardar y cargar modelos (joblib y pickle) |
| `interfaz.py` | Interfaz gráfica |
| `consola.py` | Menú de consola |

Patrones de diseño:
- **Strategy**: todos los modelos heredan de `Modelo` y se usan igual.
- **Factory**: `crear_modelo(nombre)`.
- **Productor-consumidor**: la optimización corre en un hilo aparte y manda el progreso a la interfaz por una cola.

## 5. Estructura del repositorio

```
main.py                 punto de entrada (interfaz o --consola)
prueba_gui.py           prueba mínima de Tkinter
src/demanda/            código de la aplicación
tests/unitarias/        pruebas unitarias (pytest)
tests/funcionales/      pruebas funcionales (pytest, marcador "funcional")
pyproject.toml          configuración de pytest
.github/workflows/      integración continua con GitHub Actions
docs/plan_pruebas.md    plan de pruebas
docs/normas_equipo.md   Definition of Done, ramas y commits
docs/investigacion/     investigación de librerías y métodos
docs/capturas/          capturas del manual de usuario
```
