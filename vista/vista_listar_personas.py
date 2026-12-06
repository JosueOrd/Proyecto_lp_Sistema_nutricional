"""Vista para listar, buscar y administrar personas registradas."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QTableWidgetItem, QWidget

from modelo.persona import Persona
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_listar_personas import Ui_frmListarPersonas
from vista.utilidades_vista import (
    cargar_icono,
    centrar_ventana,
    configurar_tabla_basica,
)


class VistaListarPersonas(QDialog):
    """Dialogo con tabla de personas y acciones de mantenimiento."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmListarPersonas()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["listar"]))
        configurar_tabla_basica(
            self.interfaz.tblPersonas,
            [
                "Cédula",
                "Nombre",
                "Edad",
                "Sexo",
                "Peso (kg)",
                "Altura (cm)",
                "TMB (kcal)",
                "GET (kcal)",
                "Objetivo",
            ],
        )
        self.interfaz.btnNuevo.setIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))
        self.interfaz.btnModificar.setIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        centrar_ventana(self)

    def cargar_tabla(self, personas: list[Persona], cedula_activa: str | None) -> None:
        tabla = self.interfaz.tblPersonas
        tabla.setRowCount(len(personas))
        for fila, persona in enumerate(personas):
            nombre_visible = (
                f"{persona.nombre} (Activa)"
                if cedula_activa == persona.cedula
                else persona.nombre
            )
            valores = [
                persona.cedula,
                nombre_visible,
                str(persona.edad),
                persona.sexo_texto,
                f"{persona.peso_kg:.2f}",
                f"{persona.altura_cm:.1f}",
                f"{persona.calcular_tasa_metabolica_basal():.1f}",
                f"{persona.calcular_gasto_energetico_total():.1f}",
                persona.objetivo.nombre_objetivo(),
            ]
            for columna, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                if columna in (0, 2, 4, 5, 6, 7):
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(fila, columna, celda)

    def obtener_cedula_seleccionada(self) -> str | None:
        fila = self.interfaz.tblPersonas.currentRow()
        if fila < 0:
            return None
        celda = self.interfaz.tblPersonas.item(fila, 0)
        return celda.text().strip() if celda is not None else None
