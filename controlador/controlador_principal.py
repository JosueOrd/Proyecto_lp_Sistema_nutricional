"""Controlador principal de la aplicacion NutriCore."""

import sys
from datetime import date

from PyQt6.QtWidgets import QApplication

from controlador.controlador_acceso import ControladorAcceso
from controlador.controlador_administrador import ControladorAdministrador
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_consumo import ControladorConsumo
from controlador.controlador_objetivo import ControladorObjetivo
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_reporte import ControladorReporte
from modelo.excepciones import ErrorNutricore
from modelo.rutas import asegurar_directorios_sistema
from modelo.servicio_reportes import ServicioReportes
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    confirmar_accion,
    mostrar_advertencia,
    mostrar_error,
)
from vista.vista_acerca import VistaAcerca
from vista.vista_principal import VistaPrincipal


class ControladorPrincipal:
    """Orquesta el ciclo de vida de la aplicacion y la navegacion por rol."""

    def __init__(self) -> None:
        asegurar_directorios_sistema()
        self.sistema = SistemaNutricional()
        self.servicio_reportes = ServicioReportes()

        self.controlador_persona = ControladorPersona(self.sistema)
        self.controlador_alimento = ControladorAlimento(self.sistema)
        self.controlador_consumo = ControladorConsumo(self.sistema)
        self.controlador_objetivo = ControladorObjetivo(self.sistema)
        self.controlador_reporte = ControladorReporte(
            self.sistema, self.servicio_reportes
        )
        self.controlador_acceso = ControladorAcceso(self.sistema)
        self.controlador_administrador = ControladorAdministrador(
            sistema=self.sistema,
            servicio_reportes=self.servicio_reportes,
            controlador_persona=self.controlador_persona,
            controlador_alimento=self.controlador_alimento,
            controlador_reporte=self.controlador_reporte,
            al_cambiar_cuenta=self._marcar_cambio_usuario,
        )
        self.vista_principal: VistaPrincipal | None = None
        self._cerrar_por_cambio_usuario = False

    def _marcar_cambio_usuario(self) -> None:
        self._cerrar_por_cambio_usuario = True

    def iniciar(self) -> int:
        """Inicializa PyQt6, carga persistencia, autentica y abre la vista segun el rol."""
        aplicacion = QApplication.instance() or QApplication(sys.argv)

        try:
            self.sistema.inicializar()
        except ErrorNutricore as error:
            mostrar_error(
                None,
                "Error crítico de inicio",
                f"No fue posible inicializar el almacenamiento de NutriCore:\n{error}",
            )
            return 1

        if self.sistema.advertencia_inicio:
            mostrar_advertencia(
                None,
                "Recuperación de archivos",
                self.sistema.advertencia_inicio,
            )

        while True:
            if not self.controlador_acceso.ejecutar_acceso():
                return 0

            self._cerrar_por_cambio_usuario = False
            usuario = self.sistema.usuario_activo

            if usuario is not None and usuario.es_administrador:
                self.vista_principal = None
                self.controlador_administrador.abrir_panel()
            else:
                self.vista_principal = VistaPrincipal()
                self._conectar_eventos()
                self.actualizar_resumen_principal()
                self.vista_principal.show()

            codigo_salida = aplicacion.exec()
            if not self._cerrar_por_cambio_usuario:
                return codigo_salida

    def _conectar_eventos(self) -> None:
        if self.vista_principal is None:
            return
        ui = self.vista_principal.interfaz

        ui.actMiPerfilObjetivo.triggered.connect(self._abrir_objetivos)
        ui.actRegistrarAlimento.triggered.connect(self._abrir_registro_alimento)
        ui.actListarAlimentos.triggered.connect(self._abrir_listado_alimentos)
        ui.actRegistrarConsumo.triggered.connect(self._abrir_consumo)
        ui.actAbrirReportes.triggered.connect(self._abrir_reportes)
        ui.actAcercaDe.triggered.connect(self._abrir_acerca)
        ui.actCambiarUsuario.triggered.connect(self._cambiar_usuario)
        ui.actSalir.triggered.connect(self._salir)

        ui.btnIrConsumo.clicked.connect(self._abrir_consumo)
        ui.btnIrAlimentos.clicked.connect(self._abrir_listado_alimentos)
        ui.btnIrObjetivo.clicked.connect(self._abrir_objetivos)
        ui.btnIrReportes.clicked.connect(self._abrir_reportes)

    def actualizar_resumen_principal(self, mensaje_estado: str | None = None) -> None:
        if self.vista_principal is None:
            return
        persona = self.sistema.usuario_activo
        if persona is None:
            return

        objetivo = persona.objetivo
        hoy = date.today()
        registro_hoy = persona.buscar_registro_por_fecha(hoy)
        if registro_hoy is not None:
            consumo_hoy = registro_hoy.calcular_total_dia()
            evaluacion_hoy = persona.evaluar_dia(hoy)
            estado_hoy = "Cumplida" if evaluacion_hoy.cumplido else "En progreso"
            texto_hoy = (
                f"{consumo_hoy.calorias:.1f} kcal | Prot: {consumo_hoy.proteinas:.1f} g | "
                f"Carb: {consumo_hoy.carbohidratos:.1f} g | Grasas: {consumo_hoy.grasas:.1f} g "
                f"({estado_hoy})"
            )
        else:
            texto_hoy = "Sin alimentos registrados el día de hoy."

        self.vista_principal.mostrar_resumen(
            texto_persona=f"{persona.nombre} (Cédula: {persona.cedula})",
            texto_objetivo=objetivo.nombre_objetivo(),
            texto_tmb=f"{persona.calcular_tasa_metabolica_basal():.1f} kcal/día",
            texto_get=f"{persona.calcular_gasto_energetico_total():.1f} kcal/día",
            texto_meta=(
                f"{objetivo.calorias_objetivo:.1f} kcal | "
                f"Prot: {objetivo.proteinas_objetivo:.1f} g | "
                f"Carb: {objetivo.carbohidratos_objetivo:.1f} g | "
                f"Grasas: {objetivo.grasas_objetivo:.1f} g"
            ),
            texto_hoy=texto_hoy,
        )
        if mensaje_estado:
            self.vista_principal.actualizar_estado(mensaje_estado)
        else:
            self.vista_principal.actualizar_estado(
                f"Sesión activa: {persona.nombre} ({persona.cedula})"
            )

    def _abrir_registro_alimento(self) -> None:
        if (
            self.controlador_alimento.abrir_formulario_registro(self.vista_principal)
            is not None
        ):
            self.actualizar_resumen_principal("Nuevo alimento registrado.")

    def _abrir_listado_alimentos(self) -> None:
        self.controlador_alimento.abrir_listado(
            self.vista_principal,
            al_cambiar_estado=self.actualizar_resumen_principal,
        )
        self.actualizar_resumen_principal()

    def _abrir_consumo(self) -> None:
        self.controlador_consumo.abrir_ventana_consumo(
            self.vista_principal,
            al_cambiar_estado=self.actualizar_resumen_principal,
        )
        self.actualizar_resumen_principal()

    def _abrir_objetivos(self) -> None:
        self.controlador_objetivo.abrir_ventana_objetivo(
            self.vista_principal,
            al_cambiar_estado=self.actualizar_resumen_principal,
        )
        self.actualizar_resumen_principal()

    def _abrir_reportes(self) -> None:
        self.controlador_reporte.abrir_ventana_reportes(self.vista_principal)
        self.actualizar_resumen_principal("Reportes consultados.")

    def _abrir_acerca(self) -> None:
        dialogo = VistaAcerca(self.vista_principal)
        dialogo.exec()

    def _cambiar_usuario(self) -> None:
        if not confirmar_accion(
            self.vista_principal,
            "Cerrar sesión",
            "¿Desea cerrar la sesión actual y volver al inicio de sesión?",
        ):
            return
        self.sistema.cerrar_sesion()
        self._cerrar_por_cambio_usuario = True
        if self.vista_principal is not None:
            self.vista_principal.close()

    def _salir(self) -> None:
        if confirmar_accion(
            self.vista_principal,
            "Salir de NutriCore",
            "¿Está seguro de que desea salir del sistema?",
        ):
            if self.vista_principal is not None:
                self.vista_principal.close()
