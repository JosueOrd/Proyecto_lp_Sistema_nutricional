"""Controlador para la gestion CRUD de personas y seleccion activa."""

from PyQt6.QtWidgets import QWidget

from modelo.enumeraciones import RolUsuario
from modelo.excepciones import ErrorNutricore
from modelo.persona import Persona
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    confirmar_accion,
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_listar_personas import VistaListarPersonas
from vista.vista_persona import VistaPersona


class ControladorPersona:
    """Coordina las operaciones sobre personas entre el modelo y las vistas."""

    def __init__(self, sistema: SistemaNutricional) -> None:
        self._sistema = sistema

    def registrar_persona(self, datos: dict) -> Persona:
        contrasena_inicial = datos["cedula"]
        persona = Persona(
            cedula=datos["cedula"],
            contrasena=contrasena_inicial,
            nombre=datos["nombre"],
            edad=datos["edad"],
            peso_kg=datos["peso_kg"],
            altura_cm=datos["altura_cm"],
            sexo=datos["sexo"],
            factor_actividad=datos["factor_actividad"],
            objetivo=datos.get("objetivo"),
            rol=RolUsuario.USUARIO,
            requiere_cambio_contrasena=True,
        )
        self._sistema.agregar_persona(persona)
        return persona

    def actualizar_persona(self, cedula: str, datos: dict) -> Persona:
        persona = self._sistema.buscar_persona_por_cedula(cedula)
        if persona is None:
            raise ErrorNutricore(f"No se encontró la persona con cédula {cedula}.")
        nueva_contrasena = datos.get("contrasena", "")
        persona.actualizar_perfil(
            nombre=datos["nombre"],
            edad=datos["edad"],
            peso_kg=datos["peso_kg"],
            altura_cm=datos["altura_cm"],
            sexo=datos["sexo"],
            factor_actividad=datos["factor_actividad"],
            nueva_contrasena=nueva_contrasena if nueva_contrasena else None,
            rol=datos.get("rol"),
        )
        objetivo = datos.get("objetivo")
        if objetivo is not None:
            persona.asignar_objetivo(objetivo)
        self._sistema.actualizar_persona(persona)
        return persona

    def eliminar_persona(self, cedula: str) -> None:
        self._sistema.eliminar_persona(cedula)

    def obtener_personas(self, filtro: str = "") -> list[Persona]:
        texto = filtro.strip().lower()
        personas = self._sistema.obtener_personas()
        if not texto:
            return personas
        return list(
            filter(
                lambda persona: texto in persona.cedula.lower()
                or texto in persona.nombre.lower(),
                personas,
            )
        )

    def abrir_formulario_registro(
        self,
        padre: QWidget | None = None,
    ) -> Persona | None:
        dialogo = VistaPersona(padre)
        dialogo.configurar_modo_registro()
        persona_creada: list[Persona] = []

        def guardar() -> None:
            datos = dialogo.obtener_datos_formulario()
            if not datos["cedula"] or not datos["nombre"]:
                mostrar_advertencia(
                    dialogo,
                    "Campos incompletos",
                    "Debe completar la cédula y el nombre completo.",
                )
                return
            try:
                persona = self.registrar_persona(datos)
                persona_creada.append(persona)
                mostrar_informacion(
                    dialogo,
                    "Registro exitoso",
                    f"El usuario {persona.nombre} fue registrado correctamente.\n"
                    "Su contraseña inicial es su número de cédula.",
                )
                dialogo.accept()
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error de validación", str(error))

        dialogo.interfaz.btnGuardar.clicked.connect(guardar)
        dialogo.interfaz.btnLimpiar.clicked.connect(dialogo.limpiar_campos)
        dialogo.interfaz.btnCancelar.clicked.connect(dialogo.reject)
        dialogo.exec()
        return persona_creada[0] if persona_creada else None

    def abrir_formulario_edicion(
        self,
        cedula: str,
        padre: QWidget | None = None,
    ) -> bool:
        persona = self._sistema.buscar_persona_por_cedula(cedula)
        if persona is None:
            mostrar_advertencia(
                padre,
                "Persona no encontrada",
                f"No existe una persona registrada con cédula {cedula}.",
            )
            return False

        dialogo = VistaPersona(padre)
        dialogo.configurar_modo_edicion(persona)
        actualizada = [False]

        def guardar() -> None:
            datos = dialogo.obtener_datos_formulario()
            if not datos["nombre"]:
                mostrar_advertencia(
                    dialogo,
                    "Campos incompletos",
                    "El nombre completo no puede quedar vacío.",
                )
                return
            try:
                self.actualizar_persona(cedula, datos)
                actualizada[0] = True
                mostrar_informacion(
                    dialogo,
                    "Actualización exitosa",
                    "Los datos de la persona fueron actualizados correctamente.",
                )
                dialogo.accept()
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al actualizar", str(error))

        dialogo.interfaz.btnGuardar.clicked.connect(guardar)
        dialogo.interfaz.btnLimpiar.clicked.connect(lambda: dialogo.cargar_persona(persona))
        dialogo.interfaz.btnCancelar.clicked.connect(dialogo.reject)
        dialogo.exec()
        return actualizada[0]

    def abrir_listado(
        self,
        padre: QWidget | None = None,
        al_cambiar_estado=None,
    ) -> None:
        dialogo = VistaListarPersonas(padre)

        def recargar() -> None:
            filtro = dialogo.interfaz.txtBuscar.text()
            personas = self.obtener_personas(filtro)
            activa = self._sistema.usuario_activo
            dialogo.cargar_tabla(personas, activa.cedula if activa else None)

        def limpiar() -> None:
            dialogo.interfaz.txtBuscar.clear()
            recargar()

        def nuevo() -> None:
            if self.abrir_formulario_registro(dialogo) is not None:
                recargar()
                if al_cambiar_estado:
                    al_cambiar_estado("Nueva persona registrada.")

        def modificar() -> None:
            cedula = dialogo.obtener_cedula_seleccionada()
            if not cedula:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar una persona de la tabla para modificar.",
                )
                return
            if self.abrir_formulario_edicion(cedula, dialogo):
                recargar()
                if al_cambiar_estado:
                    al_cambiar_estado(f"Datos actualizados para {cedula}.")

        def eliminar() -> None:
            cedula = dialogo.obtener_cedula_seleccionada()
            if not cedula:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar una persona de la tabla para eliminar.",
                )
                return
            if not confirmar_accion(
                dialogo,
                "Confirmar eliminación",
                f"¿Está seguro de eliminar a la persona con cédula {cedula}?",
            ):
                return
            try:
                self.eliminar_persona(cedula)
                recargar()
                mostrar_informacion(
                    dialogo,
                    "Eliminación exitosa",
                    "La persona fue eliminada del sistema.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado(f"Persona {cedula} eliminada.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "No se pudo eliminar", str(error))

        def activar_seguimiento() -> None:
            cedula = dialogo.obtener_cedula_seleccionada()
            if not cedula:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Debe seleccionar una persona de la tabla para activar su seguimiento.",
                )
                return
            try:
                persona = self._sistema.seleccionar_usuario_activo(cedula)
                recargar()
                mostrar_informacion(
                    dialogo,
                    "Seguimiento activo",
                    f"Ahora se visualiza y gestiona el seguimiento de {persona.nombre}.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado(f"Seguimiento activo: {persona.nombre}.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error", str(error))

        dialogo.interfaz.btnBuscar.clicked.connect(recargar)
        dialogo.interfaz.txtBuscar.returnPressed.connect(recargar)
        dialogo.interfaz.btnLimpiar.clicked.connect(limpiar)
        dialogo.interfaz.btnNuevo.clicked.connect(nuevo)
        dialogo.interfaz.btnModificar.clicked.connect(modificar)
        dialogo.interfaz.btnEliminar.clicked.connect(eliminar)
        dialogo.interfaz.btnSeleccionarActiva.clicked.connect(activar_seguimiento)
        dialogo.interfaz.btnCerrar.clicked.connect(dialogo.close)

        recargar()
        dialogo.exec()
