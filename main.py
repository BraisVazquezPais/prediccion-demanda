import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))


def main():
    if "--consola" in sys.argv:
        from demanda.consola import SesionConsola
        SesionConsola().ejecutar()
    else:
        from demanda.interfaz import Aplicacion
        Aplicacion().mainloop()


if __name__ == "__main__":
    main()
