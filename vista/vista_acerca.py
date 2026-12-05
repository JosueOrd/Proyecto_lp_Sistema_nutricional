"""Vista Acerca de para mostrar informacion institucional de NutriCore."""

from PyQt6.QtWidgets import QDialog, QWidget

from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_acerca import Ui_frmAcerca
from vista.utilidades_vista import (
    asignar_imagen_etiqueta,
    cargar_icono,
    centrar_ventana,
)


class VistaAcerca(QDialog):
    """Dialogo informativo acerca del sistema NutriCore."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmAcerca()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["acerca_de"]))
        asignar_imagen_etiqueta(
            self.interfaz.lblImagen,
            IMAGENES_SISTEMA["logo"],
            210,
            150,
            "NutriCore v1.0",
        )
        self.interfaz.btnCerrar.clicked.connect(self.close)
        centrar_ventana(self)
