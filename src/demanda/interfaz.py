import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from demanda import importacion, preprocesado, caracteristicas, separacion, modelos, evaluacion, persistencia
from demanda.graficas import crear_grafica
from demanda.pestana_demanda import PestanaDemanda
from demanda.pestana_optimizador import PestanaOptimizador


class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Previsión de demanda eléctrica - MLSoF")
        self.geometry("1200x780")
        self.ruta = None
        self.columna_tiempo = None
        self.columnas = []
        self.serie = None
        self.limpia = None
        self.config_preprocesado = None
        self.paso = None
        self.datos = None
        self.entrenamiento = None
        self.test = None
        self.paquete = None

        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill=tk.BOTH, expand=True)
        self.pestana_datos = ttk.Frame(self.pestanas, padding=10)
        self.pestana_demanda = ttk.Frame(self.pestanas, padding=10)
        self.pestana_modelo = ttk.Frame(self.pestanas, padding=10)
        self.pestana_optimizador = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(self.pestana_datos, text="1. Datos")
        self.pestanas.add(self.pestana_demanda, text="2. Demanda")
        self.pestanas.add(self.pestana_modelo, text="3. Modelo")
        self.pestanas.add(self.pestana_optimizador, text="4. Optimizador")

        self.crear_pestana_datos()
        self.demanda = PestanaDemanda(self, self.pestana_demanda)
        self.crear_pestana_modelo()
        self.optimizador = PestanaOptimizador(self, self.pestana_optimizador)
        self.actualizar_estado()

    def crear_pestana_datos(self):
        p = self.pestana_datos

        marco_archivo = ttk.LabelFrame(p, text="Importar fichero CSV", padding=10)
        marco_archivo.pack(fill=tk.X)
        ttk.Button(marco_archivo, text="Abrir CSV...", command=self.abrir_csv).grid(row=0, column=0, padx=5)
        self.etiqueta_ruta = ttk.Label(marco_archivo, text="Ningún fichero seleccionado")
        self.etiqueta_ruta.grid(row=0, column=1, columnspan=4, sticky=tk.W)
        ttk.Label(marco_archivo, text="Columna de tiempo (entrada):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.combo_tiempo = ttk.Combobox(marco_archivo, state="readonly", width=20)
        self.combo_tiempo.grid(row=1, column=1, padx=5)
        ttk.Label(marco_archivo, text="Columna a predecir (salida):").grid(row=1, column=2, sticky=tk.W)
        self.combo_valor = ttk.Combobox(marco_archivo, state="readonly", width=20)
        self.combo_valor.grid(row=1, column=3, padx=5)
        self.boton_importar = ttk.Button(marco_archivo, text="Importar", command=self.importar)
        self.boton_importar.grid(row=1, column=4, padx=5)

        self.tabla_previa = ttk.Treeview(p, show="headings", height=8)
        self.tabla_previa.pack(fill=tk.X, pady=10)
        self.etiqueta_importacion = ttk.Label(p, text="")
        self.etiqueta_importacion.pack(anchor=tk.W)

        marco_pre = ttk.LabelFrame(p, text="Preprocesado de valores inexistentes", padding=10)
        marco_pre.pack(fill=tk.X, pady=10)
        self.opcion_pre = tk.StringVar(value="media")
        textos = {"eliminar": "Eliminar filas", "media": "Media de una ventana", "mediana": "Mediana de una ventana", "constante": "Valor constante"}
        for i, opcion in enumerate(preprocesado.OPCIONES):
            ttk.Radiobutton(marco_pre, text=textos[opcion], value=opcion, variable=self.opcion_pre).grid(row=0, column=i, sticky=tk.W, padx=5)
        ttk.Label(marco_pre, text="Ventana (pasos):").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.ventana_pre = tk.StringVar(value="12")
        ttk.Entry(marco_pre, textvariable=self.ventana_pre, width=10).grid(row=1, column=1, sticky=tk.W)
        ttk.Label(marco_pre, text="Valor constante:").grid(row=1, column=2, sticky=tk.W)
        self.constante_pre = tk.StringVar(value="0")
        ttk.Entry(marco_pre, textvariable=self.constante_pre, width=10).grid(row=1, column=3, sticky=tk.W)
        ttk.Label(marco_pre, text="Paso temporal:").grid(row=2, column=0, sticky=tk.W)
        self.combo_paso = ttk.Combobox(marco_pre, values=list(preprocesado.PASOS), state="readonly", width=12)
        self.combo_paso.set("1 hora")
        self.combo_paso.grid(row=2, column=1, sticky=tk.W)
        self.boton_preprocesar = ttk.Button(marco_pre, text="Aplicar preprocesado", command=self.aplicar_preprocesado)
        self.boton_preprocesar.grid(row=2, column=3, pady=5)

        marco_sep = ttk.LabelFrame(p, text="Separación en entrenamiento y test", padding=10)
        marco_sep.pack(fill=tk.X)
        ttk.Label(marco_sep, text="Días para test (ventana final):").grid(row=0, column=0, sticky=tk.W)
        self.dias_test = tk.StringVar(value="30")
        ttk.Entry(marco_sep, textvariable=self.dias_test, width=10).grid(row=0, column=1, padx=5)
        self.boton_separar = ttk.Button(marco_sep, text="Separar", command=self.separar)
        self.boton_separar.grid(row=0, column=2, padx=5)
        self.etiqueta_separacion = ttk.Label(marco_sep, text="")
        self.etiqueta_separacion.grid(row=0, column=3, sticky=tk.W, padx=10)

    def crear_pestana_modelo(self):
        p = self.pestana_modelo
        barra = ttk.Frame(p)
        barra.pack(fill=tk.X)
        ttk.Label(barra, text="Método:").pack(side=tk.LEFT)
        self.combo_modelo = ttk.Combobox(barra, values=list(modelos.MODELOS), state="readonly", width=26)
        self.combo_modelo.current(0)
        self.combo_modelo.pack(side=tk.LEFT, padx=5)
        self.boton_crear = ttk.Button(barra, text="Crear modelo", command=self.crear_modelo)
        self.boton_crear.pack(side=tk.LEFT, padx=5)
        ttk.Button(barra, text="Cargar modelo...", command=self.cargar_modelo).pack(side=tk.LEFT, padx=5)
        self.boton_guardar = ttk.Button(barra, text="Guardar modelo...", command=self.guardar_modelo)
        self.boton_guardar.pack(side=tk.LEFT, padx=5)

        barra_info = ttk.Frame(p)
        barra_info.pack(fill=tk.X, pady=5)
        self.boton_descripcion = ttk.Button(barra_info, text="Descripción del modelo", command=self.ver_descripcion)
        self.boton_descripcion.pack(side=tk.LEFT, padx=5)
        self.boton_metodo = ttk.Button(barra_info, text="Método e hiperparámetros", command=self.ver_metodo)
        self.boton_metodo.pack(side=tk.LEFT, padx=5)
        self.boton_metrica = ttk.Button(barra_info, text="Métrica general", command=self.ver_metrica)
        self.boton_metrica.pack(side=tk.LEFT, padx=5)
        self.etiqueta_modelo = ttk.Label(barra_info, text="No hay ningún modelo disponible")
        self.etiqueta_modelo.pack(side=tk.LEFT, padx=15)

        marco = ttk.Frame(p)
        marco.pack(fill=tk.BOTH, expand=True, pady=5)
        self.figura_modelo, self.ejes_modelo, self.lienzo_modelo = crear_grafica(marco)

    def estado(self, condicion):
        return "normal" if condicion else "disabled"

    def actualizar_estado(self):
        self.boton_importar.config(state=self.estado(self.ruta is not None))
        self.boton_preprocesar.config(state=self.estado(self.serie is not None))
        self.boton_separar.config(state=self.estado(self.datos is not None))
        self.boton_crear.config(state=self.estado(self.entrenamiento is not None))
        hay_modelo = self.paquete is not None
        for boton in [self.boton_guardar, self.boton_descripcion, self.boton_metodo, self.boton_metrica]:
            boton.config(state=self.estado(hay_modelo))
        self.pestanas.tab(self.pestana_optimizador, state=self.estado(hay_modelo))
        self.optimizador.actualizar()

    def abrir_csv(self):
        ruta = filedialog.askopenfilename(filetypes=[("Ficheros CSV", "*.csv"), ("Todos", "*.*")])
        if not ruta:
            return
        try:
            self.columnas = importacion.leer_columnas(ruta)
            previa = importacion.previsualizar(ruta)
        except importacion.ErrorImportacion as error:
            messagebox.showerror("Error al abrir", str(error))
            return
        self.ruta = ruta
        self.etiqueta_ruta.config(text=os.path.basename(ruta))
        self.combo_tiempo.config(values=self.columnas)
        self.combo_valor.config(values=self.columnas)
        self.combo_tiempo.set(self.columnas[0])
        self.combo_valor.set("Real" if "Real" in self.columnas else self.columnas[1])
        self.mostrar_previa(previa)
        self.etiqueta_importacion.config(text="Vista previa de las primeras filas. Elige las columnas y pulsa Importar.")
        self.actualizar_estado()

    def mostrar_previa(self, tabla):
        self.tabla_previa.delete(*self.tabla_previa.get_children())
        columnas = [str(c) for c in tabla.columns]
        self.tabla_previa.config(columns=columnas)
        for col in columnas:
            self.tabla_previa.heading(col, text=col)
            self.tabla_previa.column(col, width=140, anchor=tk.CENTER)
        for fila in tabla.itertuples(index=False):
            self.tabla_previa.insert("", tk.END, values=[str(v) for v in fila])

    def importar(self):
        try:
            self.serie = importacion.importar_csv(self.ruta, self.combo_tiempo.get(), self.combo_valor.get())
        except importacion.ErrorImportacion as error:
            messagebox.showerror("Error al importar", str(error))
            return
        self.columna_tiempo = self.combo_tiempo.get()
        self.limpia = None
        self.datos = None
        self.entrenamiento = None
        self.test = None
        vacios = preprocesado.contar_vacios(self.serie)
        paso = self.serie.index[1] - self.serie.index[0]
        texto = "Importados " + str(len(self.serie)) + " pasos temporales de " + str(paso) + " (" + self.serie.index.min().strftime("%d/%m/%Y") + " - " + self.serie.index.max().strftime("%d/%m/%Y") + "). Valores inexistentes: " + str(vacios)
        self.etiqueta_importacion.config(text=texto)
        self.etiqueta_separacion.config(text="")
        if vacios > 0:
            messagebox.showwarning("Valores inexistentes", "Se han detectado " + str(vacios) + " valores inexistentes. Elige cómo tratarlos en el preprocesado.")
        else:
            messagebox.showinfo("Importación correcta", "Datos importados correctamente. No hay valores inexistentes.")
        self.actualizar_estado()

    def parametro_preprocesado(self):
        opcion = self.opcion_pre.get()
        if opcion in ["media", "mediana"]:
            return self.ventana_pre.get()
        if opcion == "constante":
            return self.constante_pre.get()
        return None

    def aplicar_preprocesado(self):
        opcion = self.opcion_pre.get()
        parametro = self.parametro_preprocesado()
        paso = preprocesado.PASOS[self.combo_paso.get()]
        if not messagebox.askyesno("Confirmar", "¿Aplicar el preprocesado '" + opcion + "' con paso temporal de " + self.combo_paso.get() + "?"):
            return
        try:
            limpia = preprocesado.preprocesar(self.serie, opcion, parametro)
            limpia = preprocesado.cambiar_paso(limpia, paso)
            datos = caracteristicas.crear_caracteristicas(limpia)
        except preprocesado.ErrorPreprocesado as error:
            messagebox.showerror("Error en el preprocesado", str(error) + "\n\nModifica las opciones y vuelve a intentarlo.")
            return
        if len(datos) == 0:
            messagebox.showerror("Error en el preprocesado", "No hay datos suficientes (hacen falta al menos 8 días)")
            return
        self.limpia = limpia
        self.config_preprocesado = {"opcion": opcion, "parametro": parametro}
        self.paso = paso
        self.datos = datos
        self.entrenamiento = None
        self.test = None
        messagebox.showinfo("Preprocesado completado", "Preprocesado completado con éxito: " + str(len(datos)) + " filas listas para crear modelos.")
        self.actualizar_estado()

    def separar(self):
        try:
            dias = int(self.dias_test.get())
            self.entrenamiento, self.test = separacion.separar_entrenamiento_test(self.datos, dias)
        except ValueError:
            messagebox.showerror("Error", "Los días tienen que ser un número entero")
            return
        except separacion.ErrorSeparacion as error:
            messagebox.showerror("Error en la separación", str(error))
            return
        self.etiqueta_separacion.config(text="Entrenamiento: " + str(len(self.entrenamiento)) + " filas   Test: " + str(len(self.test)) + " filas")
        messagebox.showinfo("Separación correcta", "Separación realizada correctamente.\nEntrenamiento: " + str(len(self.entrenamiento)) + " filas\nTest: " + str(len(self.test)) + " filas")
        self.actualizar_estado()

    def crear_modelo(self):
        nombre = self.combo_modelo.get()
        try:
            modelo = modelos.crear_modelo(nombre)
            resultado = evaluacion.entrenar_y_evaluar(modelo, self.entrenamiento, self.test)
        except Exception as error:
            messagebox.showerror("Error al crear el modelo", "No se ha podido crear el modelo: " + str(error))
            return
        metricas = {"entrenamiento": resultado["entrenamiento"], "test": resultado["test"]}
        self.paquete = persistencia.empaquetar(modelo, metricas, str(self.serie.name), self.paso, self.config_preprocesado, self.columna_tiempo)
        self.etiqueta_modelo.config(text="Modelo actual: " + nombre + " (creado)")
        self.dibujar_prediccion(resultado["prediccion"])
        messagebox.showinfo("Modelo creado", "Modelo creado correctamente.\n\nError de entrenamiento:\n" + evaluacion.texto_metricas(resultado["entrenamiento"]) + "\n\nMétrica general (test):\n" + evaluacion.texto_metricas(resultado["test"]))
        self.actualizar_estado()

    def dibujar_prediccion(self, prediccion):
        observado = self.test["valor"]
        self.ejes_modelo.clear()
        self.ejes_modelo.scatter(observado.index, observado.values, s=6, color="tab:blue", label="Observaciones")
        self.ejes_modelo.plot(prediccion.index, prediccion.values, color="tab:orange", linewidth=1.2, label="Predicción")
        self.ejes_modelo.set_title(self.paquete["metodo"] + " - conjunto de test")
        self.ejes_modelo.set_ylabel("MW")
        self.ejes_modelo.legend()
        self.ejes_modelo.grid(True)
        self.figura_modelo.autofmt_xdate()
        self.lienzo_modelo.draw()

    def ver_descripcion(self):
        p = self.paquete
        messagebox.showinfo("Descripción del modelo", p["descripcion"] + "\n\nVariable observada: " + p["variable"] + "\nPaso temporal: " + p["paso"])

    def ver_metodo(self):
        p = self.paquete
        texto = "Método: " + p["metodo"] + "\nLibrería: " + p["modelo"].libreria + "\n\nHiperparámetros:\n"
        if len(p["hiperparametros"]) == 0:
            texto += "  (este método no tiene hiperparámetros)"
        for clave in p["hiperparametros"]:
            texto += "  " + clave + " = " + str(p["hiperparametros"][clave]) + "\n"
        messagebox.showinfo("Método e hiperparámetros", texto)

    def ver_metrica(self):
        texto = ""
        for conjunto in self.paquete["metricas"]:
            texto += conjunto.capitalize() + ":\n" + evaluacion.texto_metricas(self.paquete["metricas"][conjunto]) + "\n\n"
        messagebox.showinfo("Métrica general del modelo", texto)

    def guardar_modelo(self):
        self.guardar_paquete(self.paquete)

    def guardar_paquete(self, paquete):
        ruta = filedialog.asksaveasfilename(defaultextension=".joblib", filetypes=[("joblib", "*.joblib"), ("pickle", "*.pkl")])
        if not ruta:
            return
        try:
            persistencia.guardar(paquete, ruta)
        except persistencia.ErrorPersistencia as error:
            messagebox.showerror("Error al guardar", str(error))
            return
        messagebox.showinfo("Modelo guardado", "Modelo guardado en " + os.path.basename(ruta))

    def cargar_modelo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Modelos", "*.joblib *.pkl"), ("Todos", "*.*")])
        if not ruta:
            return
        try:
            paquete = persistencia.cargar(ruta)
        except persistencia.ErrorPersistencia as error:
            messagebox.showerror("Error al cargar", str(error))
            return
        self.paquete = paquete
        persistencia.mostrar_en_consola(paquete)
        self.etiqueta_modelo.config(text="Modelo actual: " + paquete["metodo"] + " (cargado de " + os.path.basename(ruta) + ")")
        if self.test is not None and self.paso == paquete["paso"]:
            try:
                self.dibujar_prediccion(evaluacion.predecir(paquete["modelo"], self.test))
            except evaluacion.ErrorPrediccion as error:
                messagebox.showwarning("No se puede predecir", str(error))
        messagebox.showinfo("Modelo cargado", "Modelo cargado correctamente.\n\n" + persistencia.describir(paquete))
        self.actualizar_estado()
