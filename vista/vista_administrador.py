"""Vista del panel de administracion de NutriCore."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem

from modelo.persona import Persona
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_administrador import Ui_VentanaAdministrador
from vista.utilidades_vista import (
    asignar_imagen_etiqueta,
    cargar_icono,
    centrar_ventana,
    configurar_tabla_basica,
)


class VistaAdministrador(QMainWindow):
    """Ventana principal de administracion de usuarios y reportes generales."""

    def __init__(self) -> None:
        super().__init__()
        self.interfaz = Ui_VentanaAdministrador()
        self.interfaz.setupUi(self)
        self._configurar_recursos()
        configurar_tabla_basica(
            self.interfaz.tblUsuarios,
            [
                "Cédula",
                "Nombre",
                "Rol",
                "Edad",
                "Sexo",
                "Objetivo",
                "Días reg.",
                "Días cumpl.",
                "Prom. kcal",
                "Último peso (kg)",
            ],
        )
        centrar_ventana(self)
        self.actualizar_estado("Panel de administración listo.")

    def _configurar_recursos(self) -> None:
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["logo"]))
        asignar_imagen_etiqueta(
            self.interfaz.lblLogo,
            IMAGENES_SISTEMA["logo"],
            72,
            72,
            "NutriCore",
        )

        icono_registrar = cargar_icono(IMAGENES_SISTEMA["registrar"])
        icono_listar = cargar_icono(IMAGENES_SISTEMA["listar"])
        icono_mostrar = cargar_icono(IMAGENES_SISTEMA["mostrar"])
        icono_acerca = cargar_icono(IMAGENES_SISTEMA["acerca_de"])

        self.interfaz.actRegistrarUsuario.setIcon(icono_registrar)
        self.interfaz.actModificarUsuario.setIcon(icono_mostrar)
        self.interfaz.actEliminarUsuario.setIcon(icono_listar)
        self.interfaz.actGestionAlimentos.setIcon(icono_listar)
        self.interfaz.actActualizarReportes.setIcon(icono_mostrar)
        self.interfaz.actAcercaDe.setIcon(icono_acerca)

        self.interfaz.btnRegistrarUsuario.setIcon(icono_registrar)
        self.interfaz.btnModificarUsuario.setIcon(icono_mostrar)
        self.interfaz.btnVerReportesUsuario.setIcon(icono_listar)
        self.interfaz.btnGestionAlimentos.setIcon(icono_listar)
        self.interfaz.btnActualizarReportes.setIcon(icono_mostrar)

    def actualizar_estado(self, mensaje: str) -> None:
        self.interfaz.barraEstado.showMessage(mensaje)

    def mostrar_reporte_general(
        self,
        resumen: dict,
        personas_filtradas: list[Persona],
        cedula_admin_actual: str,
    ) -> None:
        self.interfaz.lblTotalUsuariosValor.setText(
            f"{resumen['total_usuarios']} usuarios regulares | "
            f"{resumen['total_administradores']} administrador(es) "
            f"(Total cuentas: {resumen['total_cuentas']})"
        )
        self.interfaz.lblDistribucionSexoValor.setText(
            f"Masculino: {resumen['usuarios_masculino']} | "
            f"Femenino: {resumen['usuarios_femenino']}"
        )
        self.interfaz.lblEdadPromedioValor.setText(
            f"{resumen['edad_promedio']:.1f} años"
        )
        self.interfaz.lblCatalogoValor.setText(
            f"{resumen['total_alimentos']} alimentos "
            f"(Naturales: {resumen['alimentos_naturales']} | "
            f"Procesados: {resumen['alimentos_procesados']})"
        )
        self.interfaz.lblObjetivosValor.setText(
            f"Pérdida de peso: {resumen['objetivo_perdida']} | "
            f"Ganancia de masa: {resumen['objetivo_ganancia']} | "
            f"Mantenimiento: {resumen['objetivo_mantenimiento']}"
        )
        self.interfaz.lblActividadGlobalValor.setText(
            f"{resumen['total_registros_diarios']} jornadas registradas | "
            f"Promedio calórico global: {resumen['promedio_calorico_global']:.1f} kcal/día"
        )

        mapa_detalle = {
            item["cedula"]: item for item in resumen["detalle_usuarios"]
        }
        tabla = self.interfaz.tblUsuarios
        tabla.setRowCount(len(personas_filtradas))

        for fila, persona in enumerate(personas_filtradas):
            detalle = mapa_detalle.get(persona.cedula)
            dias_reg = str(detalle["dias_registrados"]) if detalle else "0"
            dias_cumpl = str(detalle["dias_cumplidos"]) if detalle else "0"
            prom_cal = (
                f"{detalle['promedio_calorias']:.1f}" if detalle else "0.0"
            )
            ultimo_peso = (
                f"{detalle['ultimo_peso']:.1f}"
                if detalle
                else f"{persona.peso_kg:.1f}"
            )
            nombre_visible = (
                f"{persona.nombre} (Sesión actual)"
                if persona.cedula == cedula_admin_actual
                else persona.nombre
            )
            valores = [
                persona.cedula,
                nombre_visible,
                persona.rol.value,
                str(persona.edad),
                persona.sexo_texto,
                persona.objetivo.nombre_objetivo(),
                dias_reg,
                dias_cumpl,
                prom_cal,
                ultimo_peso,
            ]
            for columna, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                if columna not in (1, 5):
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(fila, columna, celda)

    def obtener_cedula_seleccionada(self) -> str | None:
        fila = self.interfaz.tblUsuarios.currentRow()
        if fila < 0:
            return None
        celda = self.interfaz.tblUsuarios.item(fila, 0)
        return celda.text().strip() if celda is not None else None
