"""Vista para registrar y modificar personas."""

from PyQt6.QtWidgets import QButtonGroup, QDialog, QWidget

from modelo.enumeraciones import NivelActividad
from modelo.objetivo_nutricional import GananciaMasa, Mantenimiento, PerdidaPeso
from modelo.persona import Persona
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_persona import Ui_frmPersona
from vista.utilidades_vista import cargar_icono, centrar_ventana


class VistaPersona(QDialog):
    """Formulario de registro o edicion de los datos de una persona."""

    OPCIONES_OBJETIVO = (
        ("Mantenimiento", "mantenimiento"),
        ("Perdida de peso (-400 kcal)", "perdida"),
        ("Ganancia de masa (+350 kcal)", "ganancia"),
    )

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmPersona()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))
        self._configurar_controles()
        centrar_ventana(self)

    def _configurar_controles(self) -> None:
        self.grupo_sexo = QButtonGroup(self)
        self.grupo_sexo.addButton(self.interfaz.rbtMasculino)
        self.grupo_sexo.addButton(self.interfaz.rbtFemenino)

        self.interfaz.cmbActividad.clear()
        for nivel in NivelActividad:
            self.interfaz.cmbActividad.addItem(nivel.etiqueta, nivel.factor)

        self.interfaz.cmbObjetivo.clear()
        for etiqueta, clave in self.OPCIONES_OBJETIVO:
            self.interfaz.cmbObjetivo.addItem(etiqueta, clave)

    def configurar_modo_registro(self) -> None:
        self.setWindowTitle("NutriCore - Registrar Persona")
        self.interfaz.lblTitulo.setText("Registrar Nueva Persona")
        self.interfaz.txtCedula.setReadOnly(False)
        self.interfaz.txtContrasena.setEnabled(False)
        self.interfaz.txtContrasena.setPlaceholderText(
            "Se asignará su cédula como contraseña inicial"
        )
        self.interfaz.btnGuardar.setText("Guardar")
        self.interfaz.cmbObjetivo.setEnabled(True)
        self.limpiar_campos()
        self.interfaz.txtCedula.setFocus()

    def configurar_modo_edicion(self, persona: Persona) -> None:
        self.setWindowTitle("NutriCore - Modificar Persona")
        self.interfaz.lblTitulo.setText("Modificar Datos de Persona")
        self.interfaz.txtCedula.setReadOnly(True)
        if persona.cedula == "admin":
            self.interfaz.txtContrasena.setEnabled(False)
            self.interfaz.txtContrasena.setPlaceholderText(
                "La contraseña de admin es fija"
            )
        else:
            self.interfaz.txtContrasena.setEnabled(True)
            self.interfaz.txtContrasena.setPlaceholderText(
                "Dejar vacío para conservar contraseña actual"
            )
        self.interfaz.btnGuardar.setText("Actualizar")
        self.interfaz.cmbObjetivo.setEnabled(True)
        self.cargar_persona(persona)
        self.interfaz.txtNombre.setFocus()

    def cargar_persona(self, persona: Persona) -> None:
        self.interfaz.txtCedula.setText(persona.cedula)
        self.interfaz.txtNombre.setText(persona.nombre)
        self.interfaz.txtContrasena.clear()
        self.interfaz.spnEdad.setValue(persona.edad)
        self.interfaz.rbtMasculino.setChecked(persona.sexo == "M")
        self.interfaz.rbtFemenino.setChecked(persona.sexo == "F")
        self.interfaz.dspnPeso.setValue(persona.peso_kg)
        self.interfaz.dspnAltura.setValue(persona.altura_cm)

        nivel = NivelActividad.desde_factor(persona.factor_actividad)
        indice_actividad = self.interfaz.cmbActividad.findData(nivel.factor)
        if indice_actividad >= 0:
            self.interfaz.cmbActividad.setCurrentIndex(indice_actividad)

        clave_objetivo = "mantenimiento"
        if isinstance(persona.objetivo, PerdidaPeso):
            clave_objetivo = "perdida"
        elif isinstance(persona.objetivo, GananciaMasa):
            clave_objetivo = "ganancia"
        indice_obj = self.interfaz.cmbObjetivo.findData(clave_objetivo)
        if indice_obj >= 0:
            self.interfaz.cmbObjetivo.setCurrentIndex(indice_obj)

    def limpiar_campos(self) -> None:
        if not self.interfaz.txtCedula.isReadOnly():
            self.interfaz.txtCedula.clear()
        self.interfaz.txtNombre.clear()
        self.interfaz.txtContrasena.clear()
        self.interfaz.spnEdad.setValue(25)
        self.interfaz.rbtMasculino.setChecked(True)
        self.interfaz.dspnPeso.setValue(70.0)
        self.interfaz.dspnAltura.setValue(170.0)
        self.interfaz.cmbActividad.setCurrentIndex(2)
        self.interfaz.cmbObjetivo.setCurrentIndex(0)

    def obtener_datos_formulario(self) -> dict:
        sexo = "M" if self.interfaz.rbtMasculino.isChecked() else "F"
        clave_obj = self.interfaz.cmbObjetivo.currentData()
        if clave_obj == "perdida":
            objetivo = PerdidaPeso(400.0)
        elif clave_obj == "ganancia":
            objetivo = GananciaMasa(350.0)
        else:
            objetivo = Mantenimiento()

        return {
            "cedula": self.interfaz.txtCedula.text().strip(),
            "nombre": self.interfaz.txtNombre.text().strip(),
            "contrasena": self.interfaz.txtContrasena.text(),
            "edad": self.interfaz.spnEdad.value(),
            "sexo": sexo,
            "peso_kg": self.interfaz.dspnPeso.value(),
            "altura_cm": self.interfaz.dspnAltura.value(),
            "factor_actividad": float(self.interfaz.cmbActividad.currentData()),
            "objetivo": objetivo,
        }
