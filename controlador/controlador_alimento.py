"""Controlador para la gestion CRUD del catalogo de alimentos."""

from PyQt6.QtWidgets import QWidget

from modelo.alimento import Alimento, AlimentoNatural, AlimentoProcesado
from modelo.consumo_nutricional import ConsumoNutricional
from modelo.excepciones import ErrorNutricore
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    confirmar_accion,
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_alimento import VistaAlimento
from vista.vista_listar_alimentos import VistaListarAlimentos


class ControladorAlimento:
    """Coordina el mantenimiento y consulta del catalogo de alimentos."""

    def __init__(self, sistema: SistemaNutricional) -> None:
        self._sistema = sistema

    def construir_alimento(self, datos: dict) -> Alimento:
        aporte = ConsumoNutricional(
            calorias=datos["calorias"],
            proteinas=datos["proteinas"],
            carbohidratos=datos["carbohidratos"],
            grasas=datos["grasas"],
        )
        if datos["es_natural"]:
            return AlimentoNatural(
                codigo=datos["codigo"],
                nombre=datos["nombre"],
                porcion_referencia_gramos=datos["porcion_referencia_gramos"],
                aporte_base=aporte,
                grupo_alimento=datos["grupo_alimento"],
                origen=datos["origen"],
            )
        return AlimentoProcesado(
            codigo=datos["codigo"],
            nombre=datos["nombre"],
            porcion_referencia_gramos=datos["porcion_referencia_gramos"],
            aporte_base=aporte,
            marca=datos["marca"],
            sodio_mg=datos["sodio_mg"],
            azucares_anadidos_gramos=datos["azucares_anadidos_gramos"],
            sellos_advertencia=datos["sellos_advertencia"],
        )

    def registrar_alimento(self, datos: dict) -> Alimento:
        alimento = self.construir_alimento(datos)
        self._sistema.agregar_alimento(alimento)
        return alimento

    def actualizar_alimento(self, datos: dict) -> Alimento:
        alimento = self.construir_alimento(datos)
        self._sistema.actualizar_alimento(alimento)
        return alimento

    def eliminar_alimento(self, codigo: str) -> None:
        self._sistema.eliminar_alimento(codigo)

    def obtener_alimentos(
        self,
        texto_busqueda: str = "",
        tipo_filtro: str = "Todos",
    ) -> list[Alimento]:
        alimentos = self._sistema.obtener_alimentos()
        texto = texto_busqueda.strip().lower()
        if texto:
            alimentos = list(
                filter(
                    lambda alimento: texto in alimento.codigo.lower()
                    or texto in alimento.nombre.lower(),
                    alimentos,
                )
            )
        if tipo_filtro in ("Natural", "Procesado"):
            alimentos = list(
                filter(
                    lambda alimento: alimento.tipo_etiqueta() == tipo_filtro,
                    alimentos,
                )
            )
        return alimentos

    def abrir_formulario_registro(
        self,
        padre: QWidget | None = None,
    ) -> Alimento | None:
        dialogo = VistaAlimento(padre)
        dialogo.configurar_modo_registro(self._sistema.generar_codigo_alimento())
        alimento_creado: list[Alimento] = []

        def guardar() -> None:
            datos = dialogo.obtener_datos_formulario()
            if not datos["codigo"] or not datos["nombre"]:
                mostrar_advertencia(
                    dialogo,
                    "Campos requeridos",
                    "Debe ingresar el código y el nombre del alimento.",
                )
                return
            try:
                alimento = self.registrar_alimento(datos)
                alimento_creado.append(alimento)
                mostrar_informacion(
                    dialogo,
                    "Registro exitoso",
                    f"El alimento {alimento.nombre} fue agregado al catálogo.",
                )
                dialogo.accept()
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error de validación", str(error))

        dialogo.interfaz.btnGuardar.clicked.connect(guardar)
        dialogo.interfaz.btnLimpiar.clicked.connect(dialogo.limpiar_campos)
        dialogo.interfaz.btnCancelar.clicked.connect(dialogo.reject)
        dialogo.exec()
        return alimento_creado[0] if alimento_creado else None

    def abrir_formulario_edicion(
        self,
        codigo: str,
        padre: QWidget | None = None,
    ) -> bool:
        alimento = self._sistema.buscar_alimento_por_codigo(codigo)
        if alimento is None:
            mostrar_advertencia(
                padre,
                "Alimento no encontrado",
                f"No existe un alimento registrado con código {codigo}.",
            )
            return False

        dialogo = VistaAlimento(padre)
        dialogo.configurar_modo_edicion(alimento)
        actualizado = [False]

        def guardar() -> None:
            datos = dialogo.obtener_datos_formulario()
            try:
                self.actualizar_alimento(datos)
                actualizado[0] = True
                mostrar_informacion(
                    dialogo,
                    "Actualización exitosa",
                    "El alimento fue actualizado correctamente.",
                )
                dialogo.accept()
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al actualizar", str(error))

        dialogo.interfaz.btnGuardar.clicked.connect(guardar)
        dialogo.interfaz.btnLimpiar.clicked.connect(
            lambda: dialogo.cargar_alimento(alimento)
        )
        dialogo.interfaz.btnCancelar.clicked.connect(dialogo.reject)
        dialogo.exec()
        return actualizado[0]

    def abrir_listado(
        self,
        padre: QWidget | None = None,
        al_cambiar_estado=None,
    ) -> None:
        dialogo = VistaListarAlimentos(padre)

        def recargar() -> None:
            alimentos = self.obtener_alimentos(
                dialogo.interfaz.txtBuscar.text(),
                dialogo.interfaz.cmbTipoFiltro.currentText(),
            )
            dialogo.cargar_tabla(alimentos)

        def limpiar() -> None:
            dialogo.interfaz.txtBuscar.clear()
            dialogo.interfaz.cmbTipoFiltro.setCurrentIndex(0)
            recargar()

        def nuevo() -> None:
            if self.abrir_formulario_registro(dialogo) is not None:
                recargar()
                if al_cambiar_estado:
                    al_cambiar_estado("Nuevo alimento agregado al catálogo.")

        def modificar() -> None:
            codigo = dialogo.obtener_codigo_seleccionado()
            if not codigo:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar un alimento de la tabla para modificar.",
                )
                return
            if self.abrir_formulario_edicion(codigo, dialogo):
                recargar()
                if al_cambiar_estado:
                    al_cambiar_estado(f"Alimento {codigo} actualizado.")

        def eliminar() -> None:
            codigo = dialogo.obtener_codigo_seleccionado()
            if not codigo:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar un alimento de la tabla para eliminar.",
                )
                return
            if not confirmar_accion(
                dialogo,
                "Confirmar eliminación",
                f"¿Está seguro de eliminar el alimento {codigo} del catálogo?",
            ):
                return
            try:
                self.eliminar_alimento(codigo)
                recargar()
                mostrar_informacion(
                    dialogo,
                    "Eliminación exitosa",
                    "El alimento fue eliminado del catálogo.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado(f"Alimento {codigo} eliminado.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al eliminar", str(error))

        def ver_detalle() -> None:
            codigo = dialogo.obtener_codigo_seleccionado()
            if not codigo:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar un alimento de la tabla para ver su detalle.",
                )
                return
            alimento = self._sistema.buscar_alimento_por_codigo(codigo)
            if alimento is None:
                mostrar_error(
                    dialogo,
                    "Alimento no encontrado",
                    f"No se encontró el alimento con código {codigo}.",
                )
                return
            aporte = alimento.aporte_base
            mensaje = (
                f"Código: {alimento.codigo}\n"
                f"Nombre: {alimento.nombre}\n"
                f"Tipo: {alimento.tipo_etiqueta()}\n"
                f"Porción de referencia: {alimento.porcion_referencia_gramos:.1f} g\n\n"
                f"Aporte nutricional base:\n"
                f"  - Calorías: {aporte.calorias:.1f} kcal\n"
                f"  - Proteínas: {aporte.proteinas:.1f} g\n"
                f"  - Carbohidratos: {aporte.carbohidratos:.1f} g\n"
                f"  - Grasas: {aporte.grasas:.1f} g\n\n"
                f"Detalle:\n{alimento.resumen_detalle()}"
            )
            mostrar_informacion(dialogo, f"Detalle de {alimento.nombre}", mensaje)

        dialogo.interfaz.btnBuscar.clicked.connect(recargar)
        dialogo.interfaz.txtBuscar.returnPressed.connect(recargar)
        dialogo.interfaz.cmbTipoFiltro.currentIndexChanged.connect(recargar)
        dialogo.interfaz.btnLimpiar.clicked.connect(limpiar)
        dialogo.interfaz.btnNuevo.clicked.connect(nuevo)
        dialogo.interfaz.btnModificar.clicked.connect(modificar)
        dialogo.interfaz.btnEliminar.clicked.connect(eliminar)
        dialogo.interfaz.btnDetalle.clicked.connect(ver_detalle)
        dialogo.interfaz.btnCerrar.clicked.connect(dialogo.close)

        recargar()
        dialogo.exec()
