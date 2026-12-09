# Previsión de demanda eléctrica

Aplicación de escritorio en Python para importar datos de demanda eléctrica, preprocesarlos y crear, evaluar, visualizar, guardar y optimizar modelos predictivos de series temporales.

Proyecto de la asignatura Ingeniería de Software (Grado en Inteligencia Artificial, USC), desarrollado con Scrum. Grupo C: Jesús Cacheda Fernández (Scrum Master), Brais Vázquez País, Martín Pintos Gutiérrez y Sergio Sande Cendán.

> En desarrollo (Sprint Práctica 4).

## Instalación

Requisitos: Python 3.10 o superior (con Tkinter) y Git.

```bash
git clone https://github.com/BraisVazquezPais/prediccion-demanda.git
cd prediccion-demanda.git
python -m venv .venv
```

Activar el entorno virtual:

- Windows: `.venv\Scripts\activate`
- Linux / macOS: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
```

## Pruebas

```bash
python -m pytest
```

## Normas del equipo

La Definition of Done y las normas de ramas y commits están en [docs/normas_equipo.md](docs/normas_equipo.md).
