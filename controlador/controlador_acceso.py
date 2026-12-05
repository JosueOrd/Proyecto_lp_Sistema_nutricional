"""Controlador de inicio de sesion y cambio obligatorio de contraseña inicial."""

from modelo.excepciones import ErrorAutenticacion, ErrorNutricore, ErrorPersistencia
from modelo.persona import Persona
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_acceso import VistaAcceso
from vista.vista_cambiar_contrasena import VistaCambioContrasena


class ControladorAcceso:
    """Gestiona la autenticacion por usuario/cedula y contraseña antes de abrir el sistema."""

    def __init__(self, sistema: SistemaNutricional) -> None:
        self._sistema = sistema

    def _solicitar_cambio_contrasena(
        self,
        padre: VistaAcceso,
        persona: Persona,
    ) -> bool:
        """Muestra ventana flotante obligatoria para cambiar la contraseña inicial."""
        dialogo_cambio = VistaCambioContrasena(padre)
        cambiada = [False]

        def guardar_nueva() -> None:
            nueva, confirmacion = dialogo_cambio.obtener_contrasenas()
            if not nueva or not confirmacion:
                mostrar_advertencia(
                    dialogo_cambio,
                    "Campos incompletos",
                    "Debe ingresar y confirmar la nueva contraseña.",
                )
                return
            if nueva != confirmacion:
                mostrar_advertencia(
                    dialogo_cambio,
                    "Contraseñas distintas",
                    "La nueva contraseña y su confirmación no coinciden.",
                )
                return
            try:
                self._sistema.cambiar_contrasena_primer_ingreso(persona, nueva)
                cambiada[0] = True
                mostrar_informacion(
                    dialogo_cambio,
                    "Contraseña actualizada",
                    "Su nueva contraseña ha sido guardada correctamente.",
                )
                dialogo_cambio.accept()
            except ErrorNutricore as error:
                mostrar_error(dialogo_cambio, "Error de validación", str(error))

        dialogo_cambio.interfaz.btnGuardar.clicked.connect(guardar_nueva)
        dialogo_cambio.interfaz.txtConfirmarContrasena.returnPressed.connect(
            guardar_nueva
        )
        dialogo_cambio.interfaz.btnCancelar.clicked.connect(dialogo_cambio.reject)
        dialogo_cambio.exec()
        return cambiada[0]

    def ejecutar_acceso(self) -> bool:
        """Muestra la ventana de acceso y retorna True cuando la autenticacion es valida."""
        dialogo = VistaAcceso()
        dialogo.limpiar_campos()
        autenticado = [False]

        def intentar_ingreso() -> None:
            cedula, contrasena = dialogo.obtener_credenciales()
            if not cedula:
                mostrar_advertencia(
                    dialogo,
                    "Datos incompletos",
                    "Debe ingresar su usuario o número de cédula.",
                )
                dialogo.interfaz.txtCedula.setFocus()
                return
            if not contrasena:
                mostrar_advertencia(
                    dialogo,
                    "Datos incompletos",
                    "Debe ingresar su contraseña.",
                )
                dialogo.interfaz.txtContrasena.setFocus()
                return

            try:
                persona = self._sistema.autenticar(cedula, contrasena)

                if persona.requiere_cambio_contrasena:
                    if not self._solicitar_cambio_contrasena(dialogo, persona):
                        self._sistema.cerrar_sesion()
                        dialogo.limpiar_contrasena()
                        return

                autenticado[0] = True
                perfil_texto = (
                    "Panel de Administración"
                    if persona.es_administrador
                    else "Seguimiento Nutricional"
                )
                mostrar_informacion(
                    dialogo,
                    "Bienvenido a NutriCore",
                    f"Inicio de sesión exitoso ({perfil_texto}).\n"
                    f"Bienvenido, {persona.nombre}.",
                )
                dialogo.accept()
            except ErrorAutenticacion as error:
                mostrar_error(dialogo, "Acceso denegado", str(error))
                dialogo.limpiar_contrasena()
            except ErrorPersistencia as error:
                mostrar_error(dialogo, "Error de almacenamiento", str(error))

        dialogo.interfaz.btnIngresar.clicked.connect(intentar_ingreso)
        dialogo.interfaz.txtContrasena.returnPressed.connect(intentar_ingreso)

        dialogo.exec()
        return autenticado[0]
