import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from demanda import importacion, preprocesado, caracteristicas, separacion, evaluacion, persistencia, optimizador


class PestanaOptimizador:
    def __init__(self, app, padre):
        self.app = app
        self.ruta_nueva = None
        self.resultado = None
        self.cola = queue.Queue()

        marco = ttk.LabelFrame(padre, text="Dataset actualizado y ventanas incrementales", padding=10)
        marco.pack(fill=tk.X)
        ttk.Button(marco, text="Elegir dataset actualizado...", command=self.elegir_dataset).grid(row=0, column=0, padx=5)
        self.etiqueta_ruta = ttk.Label(marco, text="Ningún fichero seleccionado")
        self.etiqueta_ruta.grid(row=0, column=1, columnspan=7, sticky=tk.W)
        self.dias = {}
        campos = [("inicial", "Entrenamiento inicial (días)", "180"), ("incremento", "Incremento (días)", "60"), ("validacion", "Validación (días)", "7"), ("test", "Test (días)", "7")]
        for i, (clave, texto, valor) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=1, column=2 * i, sticky=tk.W, pady=5)
            self.dias[clave] = tk.StringVar(value=valor)
            ttk.Entry(marco, textvariable=self.dias[clave], width=6).grid(row=1, column=2 * i + 1, sticky=tk.W, padx=5)
        self.boton_optimizar = ttk.Button(marco, text="Optimizar modelo", command=self.optimizar)
        self.boton_optimizar.grid(row=2, column=0, pady=5)
        self.etiqueta_progreso = ttk.Label(marco, text="")
        self.etiqueta_progreso.grid(row=2, column=1, columnspan=7, sticky=tk.W)

        self.etiqueta_incrementos = ttk.Label(padre, text="")
        self.etiqueta_incrementos.pack(anchor=tk.W, pady=(10, 0))
        self.tabla = ttk.Treeview(padre, columns=("inc", "ent", "val", "test"), show="headings", height=7)
        for col, texto in zip(("inc", "ent", "val", "test"), ("Incremento", "Filas entrenamiento", "Filas validación", "Filas test")):
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=150, anchor=tk.CENTER)
        self.tabla.pack(fill=tk.X, pady=5)

        marco_res = ttk.LabelFrame(padre, text="Resultados de la optimización", padding=10)
        marco_res.pack(fill=tk.BOTH, expand=True)
        self.texto = tk.Text(marco_res, height=10, wrap=tk.WORD)
        self.texto.pack(fill=tk.BOTH, expand=True)
        self.boton_guardar = ttk.Button(marco_res, text="Guardar modelo optimizado...", command=self.guardar)
        self.boton_guardar.pack(anchor=tk.E, pady=5)
        self.actualizar()

    def actualizar(self):
        self.boton_guardar.config(state="normal" if self.resultado is not None else "disabled")

    def elegir_dataset(self):
        ruta = filedialog.askopenfilename(filetypes=[("Ficheros CSV", "*.csv"), ("Todos", "*.*")])
        if ruta:
            self.ruta_nueva = ruta
            self.etiqueta_ruta.config(text=os.path.basename(ruta))

    def optimizar(self):
        if self.ruta_nueva is None:
            messagebox.showwarning("Falta el dataset", "Elige el dataset actualizado con los nuevos datos")
            return
        try:
            dias = {clave: int(self.dias[clave].get()) for clave in self.dias}
        except ValueError:
            messagebox.showerror("Error", "Los tamaños de las ventanas tienen que ser números enteros")
            return
        self.boton_optimizar.config(state="disabled")
        self.tabla.delete(*self.tabla.get_children())
        self.texto.delete("1.0", tk.END)
        self.etiqueta_incrementos.config(text="")
        hilo = threading.Thread(target=self.tarea, args=(self.ruta_nueva, dict(self.app.paquete), dias), daemon=True)
        hilo.start()
        self.app.after(200, self.revisar_cola)

    def tarea(self, ruta, paquete, dias):
        try:
            self.cola.put(("progreso", "Cargando y preprocesando el dataset actualizado..."))
            tiempo = paquete.get("columna_tiempo") or importacion.leer_columnas(ruta)[0]
            serie = importacion.importar_csv(ruta, tiempo, paquete["variable"])
            config = paquete["preprocesado"] or {"opcion": "media", "parametro": 12}
            limpia = preprocesado.preprocesar(serie, config["opcion"], config["parametro"])
            limpia = preprocesado.cambiar_paso(limpia, paquete["paso"])
            datos = caracteristicas.crear_caracteristicas(limpia)
            ventanas = separacion.ventanas_incrementales(datos, dias["inicial"], dias["incremento"], dias["validacion"], dias["test"])
            self.cola.put(("ventanas", separacion.resumen_ventanas(ventanas)))
            resultado = optimizador.optimizar(paquete["metodo"], datos, ventanas, lambda texto: self.cola.put(("progreso", texto)))
            self.cola.put(("fin", (resultado, paquete)))
        except (importacion.ErrorImportacion, preprocesado.ErrorPreprocesado, separacion.ErrorSeparacion) as error:
            self.cola.put(("error", str(error)))
        except Exception as error:
            self.cola.put(("error", "Error inesperado durante la optimización: " + str(error)))

    def revisar_cola(self):
        terminado = False
        while not self.cola.empty():
            tipo, contenido = self.cola.get()
            if tipo == "progreso":
                self.etiqueta_progreso.config(text=contenido)
            elif tipo == "ventanas":
                for fila in contenido:
                    self.tabla.insert("", tk.END, values=fila)
                self.etiqueta_incrementos.config(text="Separación realizada correctamente. Número total de incrementos: " + str(len(contenido)))
            elif tipo == "error":
                terminado = True
                self.etiqueta_progreso.config(text="Optimización cancelada")
                messagebox.showerror("Error en la optimización", contenido)
            elif tipo == "fin":
                terminado = True
                self.mostrar_resultado(*contenido)
        if terminado:
            self.boton_optimizar.config(state="normal")
            self.actualizar()
        else:
            self.app.after(200, self.revisar_cola)

    def mostrar_resultado(self, resultado, original):
        modelo = resultado["modelo"]
        metrica = resultado["metrica_general"]
        self.resultado = persistencia.empaquetar(modelo, {"general (media de los incrementos en test)": metrica}, original["variable"], original["paso"], original["preprocesado"], original.get("columna_tiempo"))
        texto = "DESCRIPCIÓN DEL MODELO\n" + modelo.descripcion + "\nVariable observada: " + original["variable"] + "   Paso temporal: " + original["paso"] + "\n\n"
        texto += "MÉTODO PREDICTIVO\n" + modelo.nombre + " (" + modelo.libreria + ")\nHiperparámetros optimizados: " + str(resultado["hiperparametros"]) + "\nMAPE medio en validación: " + format(resultado["error_validacion"], ".2f") + " %\n\n"
        texto += "MÉTRICA GENERAL DEL MODELO (media de " + str(resultado["incrementos"]) + " incrementos en test)\n" + evaluacion.texto_metricas(metrica) + "\n\n"
        texto += "BÚSQUEDA EN REJILLA\n"
        for hiperparametros, error in resultado["busqueda"]:
            texto += "  " + str(hiperparametros) + " -> MAPE validación " + format(error, ".2f") + " %\n"
        self.texto.insert("1.0", texto)
        self.etiqueta_progreso.config(text="Optimización terminada")
        messagebox.showinfo("Optimización terminada", "Modelo optimizado.\nMétrica general: " + evaluacion.texto_metricas(metrica))

    def guardar(self):
        self.app.guardar_paquete(self.resultado)
