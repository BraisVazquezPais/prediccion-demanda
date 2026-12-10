# Investigación: librerías de interfaz gráfica en Python

Historia #4 · Responsable: Sergio Sande Cendán

| Librería | Ventajas | Desventajas |
|---|---|---|
| **Tkinter** | Viene con Python (no hay que instalar nada), sencilla, multiplataforma, se integra con Matplotlib (`FigureCanvasTkAgg`) | Aspecto algo anticuado, pocos widgets avanzados |
| **PyQt / PySide** | Muy completa y profesional, Qt Designer para diseñar ventanas | Más compleja, instalación grande, licencia GPL en PyQt |
| **Kivy** | Pensada para pantallas táctiles y móviles | Aspecto poco nativo en escritorio, otra forma de programar (lenguaje KV) |
| **wxPython** | Widgets nativos de cada sistema operativo | Menos documentación y comunidad |
| **Dear PyGui** | Muy rápida (GPU), buena para gráficas en tiempo real | Estilo poco convencional, menos ejemplos |
| **PySimpleGUI** | Muy fácil para ventanas sencillas | Poco flexible en interfaces grandes; cambió a licencia de pago |

## Elección: Tkinter (con ttk)

- No hace falta instalar nada extra en Windows ni en macOS.
- Permite meter gráficas de Matplotlib dentro de la ventana, con la barra de zoom.
- Es suficiente para una aplicación con pestañas, formularios y tablas (`ttk.Notebook`, `ttk.Treeview`).

## Prueba mínima

`prueba_gui.py`: una ventana con título, un cuadro de texto y un botón que muestra un mensaje con lo escrito.

```bash
python prueba_gui.py
```

## Problema encontrado

Si la optimización se ejecuta en el mismo hilo que la interfaz, la ventana se queda congelada ("No responde") durante 30–60 segundos. La solución fue ejecutarla en un **hilo aparte** (`threading`). El hilo manda los mensajes de progreso por una **cola** (`queue.Queue`), y la interfaz la revisa cada 200 ms con `after()`. Tkinter no permite modificar los widgets desde otro hilo.
