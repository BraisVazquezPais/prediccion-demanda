import sys


def main():
    if "--consola" in sys.argv:
        from demanda.consola import SesionConsola
        SesionConsola().ejecutar()
    else:
        from demanda.interfaz import Aplicacion
        Aplicacion().mainloop()


if __name__ == "__main__":
    main()
