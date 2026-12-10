import tkinter as tk
from tkinter import ttk, messagebox


def saludar():
    nombre = entrada.get().strip()
    if nombre == "":
        messagebox.showwarning("Aviso", "Escribe tu nombre en el cuadro de texto")
    else:
        messagebox.showinfo("Mensaje", "Hola, " + nombre + ". La interfaz funciona.")


ventana = tk.Tk()
ventana.title("Prueba mínima de interfaz con Tkinter")
ventana.geometry("380x150")

ttk.Label(ventana, text="Nombre:").pack(pady=(15, 0))
entrada = ttk.Entry(ventana, width=30)
entrada.pack(pady=5)
ttk.Button(ventana, text="Mostrar mensaje", command=saludar).pack(pady=5)

ventana.mainloop()
