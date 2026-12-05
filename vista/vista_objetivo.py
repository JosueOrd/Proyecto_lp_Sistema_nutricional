"""Vista para configurar objetivos nutricionales y evaluar cumplimiento."""

from datetime import date

from PyQt6.QtCore import QDate, QLocale
from PyQt6.QtWidgets import QButtonGroup, QDialog, QWidget

from modelo.objetivo_nutricional import (
    EvaluacionObjetivo,
    GananciaMasa,
    Mantenimiento,
    PerdidaPeso,
)
from modelo.persona import Persona
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_objetivo import Ui_frmObjetivo
from vista.utilidades_vista import cargar_icono, centrar_ventana


class VistaObjetivo(QDialog):
    """Dialogo de gestion de metas energeticas y evaluacion diaria."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmObjetivo()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        self._configurar_controles()
        centrar_ventana(self)

    def _configurar_controles(self) -> None:
        self.grupo_objetivo = QButtonGroup(self)
        self.grupo_objetivo.addButton(self.interfaz.rbtPerdidaPeso)
        self.grupo_objetivo.addButton(self.interfaz.rbtGananciaMasa)
        self.grupo_objetivo.addButton(self.interfaz.rbtMantenimiento)

        self.interfaz.dtFechaEvaluacion.setLocale(
            QLocale(QLocale.Language.Spanish, QLocale.Country.Ecuador)
        )
        self.interfaz.dtFechaEvaluacion.setDisplayFormat("dd/MM/yyyy")
        self.interfaz.dtFechaEvaluacion.setCalendarPopup(True)
        self.interfaz.dtFechaEvaluacion.setDate(QDate.currentDate())

        self.interfaz.rbtPerdidaPeso.toggled.connect(self._actualizar_estado_ajuste)
        self.interfaz.rbtGananciaMasa.toggled.connect(self._actualizar_estado_ajuste)
        self.interfaz.rbtMantenimiento.toggled.connect(self._actualizar_estado_ajuste)
        self._actualizar_estado_ajuste()

    def _actualizar_estado_ajuste(self) -> None:
        usa_ajuste = not self.interfaz.rbtMantenimiento.isChecked()
        self.interfaz.dspnAjusteCalorico.setEnabled(usa_ajuste)
        if self.interfaz.rbtPerdidaPeso.isChecked():
            self.interfaz.lblAjusteCalorico.setText("Deficit calorico diario (kcal):")
        elif self.interfaz.rbtGananciaMasa.isChecked():
            self.interfaz.lblAjusteCalorico.setText("Superavit calorico diario (kcal):")
        else:
            self.interfaz.lblAjusteCalorico.setText("Ajuste calorico (no aplica):")

    def cargar_persona(self, persona: Persona) -> None:
        self.interfaz.lblPersonaValor.setText(
            f"{persona.nombre} (Cedula: {persona.cedula})"
        )
        self.interfaz.lblTmbValor.setText(
            f"{persona.calcular_tasa_metabolica_basal():.2f} kcal/dia"
        )
        self.interfaz.lblGetValor.setText(
            f"{persona.calcular_gasto_energetico_total():.2f} kcal/dia"
        )

        objetivo = persona.objetivo
        if isinstance(objetivo, PerdidaPeso):
            self.interfaz.rbtPerdidaPeso.setChecked(True)
            self.interfaz.dspnAjusteCalorico.setValue(objetivo.deficit_calorico_diario)
        elif isinstance(objetivo, GananciaMasa):
            self.interfaz.rbtGananciaMasa.setChecked(True)
            self.interfaz.dspnAjusteCalorico.setValue(objetivo.superavit_calorico_diario)
        else:
            self.interfaz.rbtMantenimiento.setChecked(True)
            self.interfaz.dspnAjusteCalorico.setValue(400.0)

        self._actualizar_estado_ajuste()
        self.interfaz.lblMetasCalculadas.setText(
            f"Metas diarias: {objetivo.calorias_objetivo:.1f} kcal | "
            f"Proteinas: {objetivo.proteinas_objetivo:.1f} g | "
            f"Carbohidratos: {objetivo.carbohidratos_objetivo:.1f} g | "
            f"Grasas: {objetivo.grasas_objetivo:.1f} g"
        )

    def obtener_objetivo_configurado(self) -> PerdidaPeso | GananciaMasa | Mantenimiento:
        ajuste = self.interfaz.dspnAjusteCalorico.value()
        if self.interfaz.rbtPerdidaPeso.isChecked():
            return PerdidaPeso(ajuste)
        if self.interfaz.rbtGananciaMasa.isChecked():
            return GananciaMasa(ajuste)
        return Mantenimiento()

    def obtener_fecha_evaluacion(self) -> date:
        fecha_qt = self.interfaz.dtFechaEvaluacion.date()
        return date(fecha_qt.year(), fecha_qt.month(), fecha_qt.day())

    def mostrar_evaluacion(self, fecha: date, evaluacion: EvaluacionObjetivo) -> None:
        estado = "CUMPLIDO" if evaluacion.cumplido else "NO CUMPLIDO"
        lineas = [
            f"Fecha evaluada: {fecha.strftime('%d/%m/%Y')} - Estado: {estado}",
            "Porcentajes de cumplimiento:",
        ]
        for nutriente, porcentaje in evaluacion.porcentajes_cumplimiento.items():
            lineas.append(f"  - {nutriente.value}: {porcentaje:.1f}%")
        lineas.append("Observaciones y situaciones detectadas:")
        for observacion in evaluacion.observaciones:
            lineas.append(f"  - {observacion}")
        self.interfaz.txaResultadoEvaluacion.setPlainText("\n".join(lineas))
