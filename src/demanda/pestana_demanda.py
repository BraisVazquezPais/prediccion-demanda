import tkinter as tk
from tkinter import ttk, messagebox

import pandas as pd

from demanda.graficas import crear_grafica


class PestanaDemanda:
    def __init__(self, app, padre):
        self.app = app
        barra = ttk.Frame(padre)
        barra.pack(fill=tk.X)
        ttk.Label(barra, text="Datos:").pack(side=tk.LEFT)
        self.combo_origen = ttk.Combobox(barra, values=["Importados", "Preprocesados"], state="readonly", width=14)
        self.combo_origen.set("Importados")
        self.combo_origen.pack(side=tk.LEFT, padx=5)
        ttk.Label(barra, text="Vista:").pack(side=tk.LEFT, padx=(15, 0))
        self.combo_vista = ttk.Combobox(barra, values=["Media diaria", "Última semana", "Último mes", "Serie completa"], state="readonly", width=14)
        self.combo_vista.set("Media diaria")
        self.combo_vista.pack(side=tk.LEFT, padx=5)
        ttk.Button(barra, text="Mostrar", command=self.mostrar).pack(side=tk.LEFT, padx=10)
        self.etiqueta = ttk.Label(barra, text="")
        self.etiqueta.pack(side=tk.LEFT, padx=10)
        marco = ttk.Frame(padre)
        marco.pack(fill=tk.BOTH, expand=True, pady=10)
        self.figura, self.ejes, self.lienzo = crear_grafica(marco)

    def elegir_serie(self):
        if self.combo_origen.get() == "Importados":
            return self.app.serie
        return self.app.limpia

    def recortar(self, serie, vista):
        if vista == "Media diaria":
            return serie.resample("D").mean()
        if vista == "Última semana":
            return serie[serie.index > serie.index.max() - pd.Timedelta(days=7)]
        if vista == "Último mes":
            return serie[serie.index > serie.index.max() - pd.Timedelta(days=30)]
        return serie

    def mostrar(self):
        serie = self.elegir_serie()
        if serie is None:
            messagebox.showwarning("Sin datos", "No hay datos " + self.combo_origen.get().lower() + ". Ve a la pestaña Datos.")
            return
        vista = self.combo_vista.get()
        serie = self.recortar(serie, vista)
        self.ejes.clear()
        self.ejes.plot(serie.index, serie.values, linewidth=0.8)
        self.ejes.set_title("Demanda " + str(self.app.serie.name) + " - " + vista.lower())
        self.ejes.set_ylabel("MW")
        self.ejes.grid(True)
        self.figura.autofmt_xdate()
        self.lienzo.draw()
        texto = "Media: " + format(float(serie.mean()), ".0f") + " MW   Máx: " + format(float(serie.max()), ".0f") + " MW   Mín: " + format(float(serie.min()), ".0f") + " MW"
        self.etiqueta.config(text=texto)
