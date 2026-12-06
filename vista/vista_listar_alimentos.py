"""Vista para consultar, buscar y administrar el catalogo de alimentos."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QTableWidgetItem, QWidget

from modelo.alimento import Alimento
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_listar_alimentos import Ui_frmListarAlimentos
from vista.utilidades_vista import (
    cargar_icono,
    centrar_ventana,
    configurar_tabla_basica,
)


class VistaListarAlimentos(QDialog):
    """Dialogo de catalogo de alimentos con filtros y acciones CRUD."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmListarAlimentos()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["listar"]))
        configurar_tabla_basica(
            self.interfaz.tblAlimentos,
            [
                "Código",
                "Nombre",
                "Tipo",
                "Porción (g)",
                "Calorías",
                "Proteínas (g)",
                "Carbohidratos (g)",
                "Grasas (g)",
            ],
        )
        self.interfaz.btnNuevo.setIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))
        self.interfaz.btnModificar.setIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        self.interfaz.btnDetalle.setIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        centrar_ventana(self)

    def cargar_tabla(self, alimentos: list[Alimento]) -> None:
        tabla = self.interfaz.tblAlimentos
        tabla.setRowCount(len(alimentos))
        for fila, alimento in enumerate(alimentos):
            aporte = alimento.aporte_base
            valores = [
                alimento.codigo,
                alimento.nombre,
                alimento.tipo_etiqueta(),
                f"{alimento.porcion_referencia_gramos:.1f}",
                f"{aporte.calorias:.1f}",
                f"{aporte.proteinas:.1f}",
                f"{aporte.carbohidratos:.1f}",
                f"{aporte.grasas:.1f}",
            ]
            for columna, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                if columna in (0, 2, 3, 4, 5, 6, 7):
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(fila, columna, celda)

    def obtener_codigo_seleccionado(self) -> str | None:
        fila = self.interfaz.tblAlimentos.currentRow()
        if fila < 0:
            return None
        celda = self.interfaz.tblAlimentos.item(fila, 0)
        return celda.text().strip() if celda is not None else None
