from demanda import importacion, preprocesado, caracteristicas, separacion, modelos, evaluacion, persistencia


class SesionConsola:
    def __init__(self):
        self.serie = None
        self.limpia = None
        self.config_preprocesado = None
        self.paso = None
        self.datos = None
        self.entrenamiento = None
        self.test = None
        self.paquete = None

    def pedir(self, texto):
        return input(texto).strip()

    def confirmar(self, texto):
        return self.pedir(texto + " (s/n): ").lower() == "s"

    def importar(self):
        ruta = self.pedir("Ruta del fichero CSV: ")
        try:
            columnas = importacion.leer_columnas(ruta)
            print("Columnas encontradas: " + ", ".join(columnas))
            tiempo = self.pedir("Columna de tiempo [" + columnas[0] + "]: ") or columnas[0]
            valor = self.pedir("Columna a predecir [" + columnas[1] + "]: ") or columnas[1]
            self.serie = importacion.importar_csv(ruta, tiempo, valor)
        except importacion.ErrorImportacion as error:
            print("ERROR: " + str(error))
            return
        print("\nPrimeras filas:")
        print(self.serie.head(10).to_string())
        print("\nDatos importados: " + str(len(self.serie)) + " pasos temporales")
        vacios = preprocesado.contar_vacios(self.serie)
        if vacios > 0:
            print("AVISO: hay " + str(vacios) + " valores inexistentes")
        self.limpia = None
        self.datos = None

    def preprocesar(self):
        if self.serie is None:
            print("Primero tienes que importar un fichero")
            return
        print("Valores inexistentes: " + str(preprocesado.contar_vacios(self.serie)))
        while True:
            print("\n1. Eliminar filas con valores inexistentes")
            print("2. Rellenar con la media de una ventana temporal")
            print("3. Rellenar con la mediana de una ventana temporal")
            print("4. Rellenar con un valor constante")
            print("0. Volver")
            opcion = self.pedir("Opción: ")
            if opcion == "0":
                return
            if opcion not in ["1", "2", "3", "4"]:
                print("Opción no válida")
                continue
            nombre = preprocesado.OPCIONES[int(opcion) - 1]
            parametro = None
            if nombre in ["media", "mediana"]:
                parametro = self.pedir("Tamaño de la ventana (pasos): ")
            elif nombre == "constante":
                parametro = self.pedir("Valor constante: ")
            print("Pasos temporales disponibles: " + ", ".join(preprocesado.PASOS))
            paso = self.pedir("Paso temporal para los modelos [1 hora]: ") or "1 hora"
            if paso not in preprocesado.PASOS:
                print("Paso temporal no válido")
                continue
            if not self.confirmar("¿Aplicar los cambios?"):
                continue
            try:
                limpia = preprocesado.preprocesar(self.serie, nombre, parametro)
                limpia = preprocesado.cambiar_paso(limpia, preprocesado.PASOS[paso])
            except preprocesado.ErrorPreprocesado as error:
                print("ERROR: " + str(error))
                print("Modifica las opciones y vuelve a intentarlo")
                continue
            datos = caracteristicas.crear_caracteristicas(limpia)
            if len(datos) == 0:
                print("ERROR: No hay datos suficientes (hacen falta al menos 8 días)")
                print("Modifica las opciones o usa un fichero con más datos")
                continue
            self.limpia = limpia
            self.config_preprocesado = {"opcion": nombre, "parametro": parametro}
            self.paso = preprocesado.PASOS[paso]
            self.datos = datos
            print("Preprocesado completado con éxito: " + str(len(self.datos)) + " filas listas")
            return

    def separar(self):
        if self.datos is None:
            print("Primero tienes que preprocesar los datos")
            return
        texto = self.pedir("Días para el conjunto de test [30]: ") or "30"
        try:
            dias = int(texto)
            self.entrenamiento, self.test = separacion.separar_entrenamiento_test(self.datos, dias)
        except ValueError:
            print("ERROR: los días tienen que ser un número entero")
            return
        except separacion.ErrorSeparacion as error:
            print("ERROR: " + str(error))
            return
        print("Entrenamiento: " + str(len(self.entrenamiento)) + " filas")
        print("Test: " + str(len(self.test)) + " filas")
        print("Separación realizada correctamente")

    def crear_modelo(self):
        if self.entrenamiento is None:
            print("Primero tienes que separar los datos")
            return
        nombres = list(modelos.MODELOS)
        for i, nombre in enumerate(nombres):
            print(str(i + 1) + ". " + nombre)
        opcion = self.pedir("Modelo: ")
        if not opcion.isdigit() or not 1 <= int(opcion) <= len(nombres):
            print("Opción no válida")
            return
        modelo = modelos.crear_modelo(nombres[int(opcion) - 1])
        resultado = evaluacion.entrenar_y_evaluar(modelo, self.entrenamiento, self.test)
        print("Error de entrenamiento -> " + evaluacion.texto_metricas(resultado["entrenamiento"]))
        print("Error de test          -> " + evaluacion.texto_metricas(resultado["test"]))
        metricas = {"entrenamiento": resultado["entrenamiento"], "test": resultado["test"]}
        self.paquete = persistencia.empaquetar(modelo, metricas, self.serie.name, self.paso, self.config_preprocesado)

    def guardar(self):
        if self.paquete is None:
            print("No hay ningún modelo creado")
            return
        ruta = self.pedir("Fichero donde guardar (.joblib o .pkl): ")
        try:
            persistencia.guardar(self.paquete, ruta)
        except persistencia.ErrorPersistencia as error:
            print("ERROR: " + str(error))
            return
        print("Modelo guardado en " + ruta)

    def cargar(self):
        ruta = self.pedir("Fichero del modelo: ")
        try:
            self.paquete = persistencia.cargar(ruta)
        except persistencia.ErrorPersistencia as error:
            print("ERROR: " + str(error))
            return
        persistencia.mostrar_en_consola(self.paquete)

    def ejecutar(self):
        acciones = {
            "1": self.importar,
            "2": self.preprocesar,
            "3": self.separar,
            "4": self.crear_modelo,
            "5": self.guardar,
            "6": self.cargar,
        }
        while True:
            print("\n===== PREVISIÓN DE DEMANDA =====")
            print("1. Importar fichero CSV")
            print("2. Preprocesar datos")
            print("3. Separar entrenamiento y test")
            print("4. Crear y evaluar modelo")
            print("5. Guardar modelo")
            print("6. Cargar modelo")
            print("0. Salir")
            opcion = self.pedir("Opción: ")
            if opcion == "0":
                break
            if opcion in acciones:
                acciones[opcion]()
            else:
                print("Opción no válida")


if __name__ == "__main__":
    SesionConsola().ejecutar()
