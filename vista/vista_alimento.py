"""Vista para registrar y modificar alimentos naturales o procesados."""

from PyQt6.QtWidgets import QButtonGroup, QDialog, QWidget

from modelo.alimento import Alimento, AlimentoNatural, AlimentoProcesado
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_alimento import Ui_frmAlimento
from vista.utilidades_vista import cargar_icono, centrar_ventana


class VistaAlimento(QDialog):
    """Formulario para el mantenimiento de alimentos del catalogo."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmAlimento()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))
        self._configurar_controles()
        centrar_ventana(self)

    def _configurar_controles(self) -> None:
        self.grupo_tipo = QButtonGroup(self)
        self.grupo_tipo.addButton(self.interfaz.rbtNatural)
        self.grupo_tipo.addButton(self.interfaz.rbtProcesado)
        self.interfaz.rbtNatural.toggled.connect(self._actualizar_panel_tipo)
        self._actualizar_panel_tipo()

    def _actualizar_panel_tipo(self) -> None:
        es_natural = self.interfaz.rbtNatural.isChecked()
        self.interfaz.grpNatural.setVisible(es_natural)
        self.interfaz.grpProcesado.setVisible(not es_natural)

    def configurar_modo_registro(self, codigo_sugerido: str) -> None:
        self.setWindowTitle("NutriCore - Registrar Alimento")
        self.interfaz.lblTitulo.setText("Registrar Nuevo Alimento")
        self.interfaz.txtCodigo.setReadOnly(False)
        self.interfaz.rbtNatural.setEnabled(True)
        self.interfaz.rbtProcesado.setEnabled(True)
        self.interfaz.btnGuardar.setText("Guardar")
        self.limpiar_campos()
        self.interfaz.txtCodigo.setPlaceholderText(f"Ej. {codigo_sugerido}")
        self.interfaz.txtCodigo.setFocus()

    def configurar_modo_edicion(self, alimento: Alimento) -> None:
        self.setWindowTitle("NutriCore - Modificar Alimento")
        self.interfaz.lblTitulo.setText("Modificar Alimento")
        self.interfaz.txtCodigo.setReadOnly(True)
        self.interfaz.rbtNatural.setEnabled(False)
        self.interfaz.rbtProcesado.setEnabled(False)
        self.interfaz.btnGuardar.setText("Actualizar")
        self.cargar_alimento(alimento)
        self.interfaz.txtNombre.setFocus()

    def cargar_alimento(self, alimento: Alimento) -> None:
        self.interfaz.txtCodigo.setText(alimento.codigo)
        self.interfaz.txtNombre.setText(alimento.nombre)
        self.interfaz.dspnPorcion.setValue(alimento.porcion_referencia_gramos)
        self.interfaz.dspnCalorias.setValue(alimento.aporte_base.calorias)
        self.interfaz.dspnProteinas.setValue(alimento.aporte_base.proteinas)
        self.interfaz.dspnCarbohidratos.setValue(alimento.aporte_base.carbohidratos)
        self.interfaz.dspnGrasas.setValue(alimento.aporte_base.grasas)

        if isinstance(alimento, AlimentoNatural):
            self.interfaz.rbtNatural.setChecked(True)
            self.interfaz.txtGrupoAlimento.setText(alimento.grupo_alimento)
            indice = self.interfaz.cmbOrigen.findText(alimento.origen)
            if indice >= 0:
                self.interfaz.cmbOrigen.setCurrentIndex(indice)
        elif isinstance(alimento, AlimentoProcesado):
            self.interfaz.rbtProcesado.setChecked(True)
            self.interfaz.txtMarca.setText(alimento.marca)
            self.interfaz.dspnSodio.setValue(alimento.sodio_mg)
            self.interfaz.dspnAzucares.setValue(alimento.azucares_anadidos_gramos)
            sellos = alimento.sellos_advertencia
            self.interfaz.chkAltoAzucar.setChecked(
                "Alto en azúcares" in sellos or "Alto en azucares" in sellos
            )
            self.interfaz.chkAltoSodio.setChecked("Alto en sodio" in sellos)
            self.interfaz.chkAltoGrasas.setChecked("Alto en grasas" in sellos)
            self.interfaz.chkAltoCalorias.setChecked(
                "Alto en calorías" in sellos or "Alto en calorias" in sellos
            )
        self._actualizar_panel_tipo()

    def limpiar_campos(self) -> None:
        if not self.interfaz.txtCodigo.isReadOnly():
            self.interfaz.txtCodigo.clear()
        self.interfaz.txtNombre.clear()
        self.interfaz.dspnPorcion.setValue(100.0)
        self.interfaz.dspnCalorias.setValue(0.0)
        self.interfaz.dspnProteinas.setValue(0.0)
        self.interfaz.dspnCarbohidratos.setValue(0.0)
        self.interfaz.dspnGrasas.setValue(0.0)
        self.interfaz.txtGrupoAlimento.clear()
        self.interfaz.cmbOrigen.setCurrentIndex(0)
        self.interfaz.txtMarca.clear()
        self.interfaz.dspnSodio.setValue(0.0)
        self.interfaz.dspnAzucares.setValue(0.0)
        self.interfaz.chkAltoAzucar.setChecked(False)
        self.interfaz.chkAltoSodio.setChecked(False)
        self.interfaz.chkAltoGrasas.setChecked(False)
        self.interfaz.chkAltoCalorias.setChecked(False)

    def obtener_datos_formulario(self) -> dict:
        sellos: list[str] = []
        if self.interfaz.chkAltoAzucar.isChecked():
            sellos.append("Alto en azúcares")
        if self.interfaz.chkAltoSodio.isChecked():
            sellos.append("Alto en sodio")
        if self.interfaz.chkAltoGrasas.isChecked():
            sellos.append("Alto en grasas")
        if self.interfaz.chkAltoCalorias.isChecked():
            sellos.append("Alto en calorías")

        return {
            "es_natural": self.interfaz.rbtNatural.isChecked(),
            "codigo": self.interfaz.txtCodigo.text().strip().upper(),
            "nombre": self.interfaz.txtNombre.text().strip(),
            "porcion_referencia_gramos": self.interfaz.dspnPorcion.value(),
            "calorias": self.interfaz.dspnCalorias.value(),
            "proteinas": self.interfaz.dspnProteinas.value(),
            "carbohidratos": self.interfaz.dspnCarbohidratos.value(),
            "grasas": self.interfaz.dspnGrasas.value(),
            "grupo_alimento": self.interfaz.txtGrupoAlimento.text().strip(),
            "origen": self.interfaz.cmbOrigen.currentText(),
            "marca": self.interfaz.txtMarca.text().strip(),
            "sodio_mg": self.interfaz.dspnSodio.value(),
            "azucares_anadidos_gramos": self.interfaz.dspnAzucares.value(),
            "sellos_advertencia": sellos,
        }
