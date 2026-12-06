"""Controlador del apartado de administracion de NutriCore."""

from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_reporte import ControladorReporte
from modelo.excepciones import ErrorNutricore
from modelo.servicio_reportes import ServicioReportes
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    confirmar_accion,
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_acerca import VistaAcerca
from vista.vista_administrador import VistaAdministrador


class ControladorAdministrador:
    """Gestiona las operaciones administrativas, CRUD de usuarios y reportes generales."""

    def __init__(
        self,
        sistema: SistemaNutricional,
        servicio_reportes: ServicioReportes,
        controlador_persona: ControladorPersona,
        controlador_alimento: ControladorAlimento,
        controlador_reporte: ControladorReporte,
        al_cambiar_cuenta=None,
    ) -> None:
        self._sistema = sistema
        self._servicio_reportes = servicio_reportes
        self._controlador_persona = controlador_persona
        self._controlador_alimento = controlador_alimento
        self._controlador_reporte = controlador_reporte
        self._al_cambiar_cuenta = al_cambiar_cuenta
        self.vista_admin: VistaAdministrador | None = None

    def abrir_panel(self) -> VistaAdministrador:
        """Crea, conecta y muestra la ventana de administracion."""
        self.vista_admin = VistaAdministrador()
        self._conectar_eventos()
        self.actualizar_vista()
        self.vista_admin.show()
        return self.vista_admin

    def _conectar_eventos(self) -> None:
        if self.vista_admin is None:
            return
        ui = self.vista_admin.interfaz

        ui.btnBuscar.clicked.connect(self.actualizar_vista)
        ui.txtBuscar.returnPressed.connect(self.actualizar_vista)
        ui.btnLimpiar.clicked.connect(self._limpiar_filtro)

        ui.btnRegistrarUsuario.clicked.connect(self._registrar_usuario)
        ui.btnModificarUsuario.clicked.connect(self._modificar_usuario)
        ui.btnEliminarUsuario.clicked.connect(self._eliminar_usuario)
        ui.btnVerReportesUsuario.clicked.connect(self._ver_reportes_usuario)
        ui.btnGestionAlimentos.clicked.connect(self._abrir_catalogo_alimentos)
        ui.btnActualizarReportes.clicked.connect(self._refrescar_reporte_manual)

        ui.actRegistrarUsuario.triggered.connect(self._registrar_usuario)
        ui.actModificarUsuario.triggered.connect(self._modificar_usuario)
        ui.actEliminarUsuario.triggered.connect(self._eliminar_usuario)
        ui.actGestionAlimentos.triggered.connect(self._abrir_catalogo_alimentos)
        ui.actActualizarReportes.triggered.connect(self._refrescar_reporte_manual)
        ui.actAcercaDe.triggered.connect(self._abrir_acerca)
        ui.actCambiarUsuario.triggered.connect(self._cambiar_cuenta)
        ui.actSalir.triggered.connect(self._salir)

    def _filtrar_personas(self, filtro: str) -> list:
        personas = self._sistema.obtener_personas()
        texto = filtro.strip().lower()
        if not texto:
            return personas
        return list(
            filter(
                lambda p: texto in p.cedula.lower()
                or texto in p.nombre.lower()
                or texto in p.rol.value.lower(),
                personas,
            )
        )

    def actualizar_vista(self, mensaje_estado: str | None = None) -> None:
        if self.vista_admin is None:
            return
        admin = self._sistema.usuario_activo
        if admin is None:
            return

        self.vista_admin.interfaz.lblAdminActivo.setText(
            f"Administrador en sesión: {admin.nombre} (Cédula: {admin.cedula})"
        )
        todas_personas = self._sistema.obtener_personas()
        catalogo = self._sistema.obtener_alimentos()
        resumen = self._servicio_reportes.reporte_general_sistema(
            todas_personas, catalogo
        )
        filtro = self.vista_admin.interfaz.txtBuscar.text()
        filtradas = self._filtrar_personas(filtro)
        self.vista_admin.mostrar_reporte_general(resumen, filtradas, admin.cedula)

        if mensaje_estado:
            self.vista_admin.actualizar_estado(mensaje_estado)
        else:
            self.vista_admin.actualizar_estado(
                f"Resumen general actualizado: {resumen['total_usuarios']} usuarios registrados."
            )

    def _limpiar_filtro(self) -> None:
        if self.vista_admin is None:
            return
        self.vista_admin.interfaz.txtBuscar.clear()
        self.actualizar_vista("Filtro de búsqueda restablecido.")

    def _refrescar_reporte_manual(self) -> None:
        self.actualizar_vista("Reportes generales actualizados.")

    def _registrar_usuario(self) -> None:
        if self.vista_admin is None:
            return
        nueva = self._controlador_persona.abrir_formulario_registro(self.vista_admin)
        if nueva is not None:
            self.actualizar_vista(f"Usuario {nueva.nombre} registrado correctamente.")

    def _modificar_usuario(self) -> None:
        if self.vista_admin is None:
            return
        cedula = self.vista_admin.obtener_cedula_seleccionada()
        if not cedula:
            mostrar_advertencia(
                self.vista_admin,
                "Selección requerida",
                "Debe seleccionar un usuario de la tabla para modificar.",
            )
            return
        if self._controlador_persona.abrir_formulario_edicion(cedula, self.vista_admin):
            self.actualizar_vista(f"Datos de usuario {cedula} actualizados.")

    def _eliminar_usuario(self) -> None:
        if self.vista_admin is None:
            return
        cedula = self.vista_admin.obtener_cedula_seleccionada()
        if not cedula:
            mostrar_advertencia(
                self.vista_admin,
                "Selección requerida",
                "Debe seleccionar un usuario de la tabla para eliminar.",
            )
            return
        if not confirmar_accion(
            self.vista_admin,
            "Confirmar eliminación",
            f"¿Está seguro de eliminar permanentemente la cuenta con cédula {cedula}?",
        ):
            return
        try:
            self._controlador_persona.eliminar_persona(cedula)
            self.actualizar_vista(f"Usuario {cedula} eliminado del sistema.")
            mostrar_informacion(
                self.vista_admin,
                "Eliminación exitosa",
                "La cuenta fue eliminada correctamente.",
            )
        except ErrorNutricore as error:
            mostrar_error(self.vista_admin, "No se pudo eliminar", str(error))

    def _ver_reportes_usuario(self) -> None:
        if self.vista_admin is None:
            return
        cedula = self.vista_admin.obtener_cedula_seleccionada()
        if not cedula:
            mostrar_advertencia(
                self.vista_admin,
                "Selección requerida",
                "Debe seleccionar un usuario de la tabla para ver sus reportes.",
            )
            return
        persona = self._sistema.buscar_persona_por_cedula(cedula)
        if persona is None:
            mostrar_error(
                self.vista_admin,
                "Usuario no encontrado",
                f"No existe una cuenta registrada con cédula {cedula}.",
            )
            return
        if persona.es_administrador:
            mostrar_advertencia(
                self.vista_admin,
                "Usuario administrador",
                "Los reportes nutricionales individuales aplican únicamente a usuarios regulares.",
            )
            return
        self._controlador_reporte.abrir_ventana_reportes(
            self.vista_admin,
            persona_objetivo=persona,
        )
        self.actualizar_vista(f"Reportes individuales de {persona.nombre} consultados.")

    def _abrir_catalogo_alimentos(self) -> None:
        if self.vista_admin is None:
            return
        self._controlador_alimento.abrir_listado(
            self.vista_admin,
            al_cambiar_estado=self.actualizar_vista,
        )
        self.actualizar_vista()

    def _abrir_acerca(self) -> None:
        dialogo = VistaAcerca(self.vista_admin)
        dialogo.exec()

    def _cambiar_cuenta(self) -> None:
        if not confirmar_accion(
            self.vista_admin,
            "Cerrar sesión",
            "¿Desea cerrar la sesión de administrador y volver al inicio de sesión?",
        ):
            return
        self._sistema.cerrar_sesion()
        if self._al_cambiar_cuenta:
            self._al_cambiar_cuenta()
        if self.vista_admin is not None:
            self.vista_admin.close()

    def _salir(self) -> None:
        if confirmar_accion(
            self.vista_admin,
            "Salir de NutriCore",
            "¿Está seguro de que desea salir del sistema?",
        ):
            if self.vista_admin is not None:
                self.vista_admin.close()
