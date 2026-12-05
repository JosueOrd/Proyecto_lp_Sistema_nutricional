"""Vista de inicio de sesion de NutriCore."""

from PyQt6.QtWidgets import QDialog, QLineEdit, QWidget

from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_acceso import Ui_frmAcceso
from vista.utilidades_vista import (
    asignar_imagen_etiqueta,
    cargar_icono,
    centrar_ventana,
)


class VistaAcceso(QDialog):
    """Dialogo de autenticacion que solicita cedula y contrasena."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmAcceso()
        self.interfaz.setupUi(self)
        self._configurar_recursos()
        self.interfaz.chkMostrarContrasena.toggled.connect(
            self._alternar_visibilidad_contrasena
        )
        centrar_ventana(self)

    def _configurar_recursos(self) -> None:
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["logo"]))
        self.interfaz.btnIngresar.setIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        asignar_imagen_etiqueta(
            self.interfaz.lblLogo,
            IMAGENES_SISTEMA["logo"],
            220,
            130,
            "NutriCore",
        )
        self.interfaz.txtContrasena.setEchoMode(QLineEdit.EchoMode.Password)

    def _alternar_visibilidad_contrasena(self, visible: bool) -> None:
        modo = (
            QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password
        )
        self.interfaz.txtContrasena.setEchoMode(modo)

    def obtener_credenciales(self) -> tuple[str, str]:
        return (
            self.interfaz.txtCedula.text().strip(),
            self.interfaz.txtContrasena.text(),
        )

    def limpiar_campos(self) -> None:
        self.interfaz.txtCedula.clear()
        self.interfaz.txtContrasena.clear()
        self.interfaz.txtCedula.setFocus()

    def limpiar_contrasena(self) -> None:
        self.interfaz.txtContrasena.clear()
        self.interfaz.txtContrasena.setFocus()
