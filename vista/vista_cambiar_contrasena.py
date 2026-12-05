"""Vista modal flotante para el cambio obligatorio de contraseña inicial."""

from PyQt6.QtWidgets import QDialog, QLineEdit, QWidget

from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_cambiar_contrasena import Ui_frmCambiarContrasena
from vista.utilidades_vista import cargar_icono, centrar_ventana


class VistaCambioContrasena(QDialog):
    """Ventana flotante para definir la contraseña personal en el primer ingreso."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmCambiarContrasena()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        self.interfaz.chkMostrarContrasena.toggled.connect(
            self._alternar_visibilidad
        )
        self._alternar_visibilidad(False)
        centrar_ventana(self)

    def _alternar_visibilidad(self, visible: bool) -> None:
        modo = (
            QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password
        )
        self.interfaz.txtNuevaContrasena.setEchoMode(modo)
        self.interfaz.txtConfirmarContrasena.setEchoMode(modo)

    def obtener_contrasenas(self) -> tuple[str, str]:
        return (
            self.interfaz.txtNuevaContrasena.text(),
            self.interfaz.txtConfirmarContrasena.text(),
        )
