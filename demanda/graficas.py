import tkinter as tk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


def crear_grafica(padre):
    figura = Figure(figsize=(8, 4.5))
    ejes = figura.add_subplot(111)
    lienzo = FigureCanvasTkAgg(figura, master=padre)
    barra = NavigationToolbar2Tk(lienzo, padre, pack_toolbar=False)
    barra.update()
    barra.pack(side=tk.BOTTOM, fill=tk.X)
    lienzo.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    return figura, ejes, lienzo
