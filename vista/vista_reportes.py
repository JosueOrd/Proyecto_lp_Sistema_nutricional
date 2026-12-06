"""Vista de reportes nutricionales de NutriCore."""

from datetime import date, timedelta

from PyQt6.QtCore import QDate, QLocale, Qt
from PyQt6.QtWidgets import QDialog, QTableWidgetItem, QWidget

from modelo.enumeraciones import Nutriente
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_reportes import Ui_frmReportes
from vista.utilidades_vista import (
    cargar_icono,
    centrar_ventana,
    configurar_tabla_basica,
)


class VistaReportes(QDialog):
    """Dialogo para ejecutar y visualizar los reportes nutricionales."""

    TIPOS_REPORTES = (
        ("1. Alimentos altos en calorías (Filtro)", "alimentos_calorias"),
        ("2. Días con incumplimiento nutricional (Filtro)", "dias_incumplimiento"),
        ("3. Consumo por momento de comida (Agrupación)", "consumo_momento"),
        ("4. Promedio y acumulado en rango de fechas (Cálculo)", "promedio_periodo"),
        ("5. Comparativa meta vs ingesta real (Cruce)", "comparativo_meta"),
        ("6. Ranking de alimentos por nutriente (Cruce)", "ranking_alimentos"),
    )

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmReportes()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["listar"]))
        self._configurar_controles()
        centrar_ventana(self)

    def _configurar_controles(self) -> None:
        configuracion_regional = QLocale(
            QLocale.Language.Spanish, QLocale.Country.Ecuador
        )
        for selector in (self.interfaz.dtFechaInicio, self.interfaz.dtFechaFin):
            selector.setLocale(configuracion_regional)
            selector.setDisplayFormat("dd/MM/yyyy")
            selector.setCalendarPopup(True)

        hoy = date.today()
        inicio = hoy - timedelta(days=7)
        self.interfaz.dtFechaInicio.setDate(QDate(inicio.year, inicio.month, inicio.day))
        self.interfaz.dtFechaFin.setDate(QDate(hoy.year, hoy.month, hoy.day))

        self.interfaz.cmbTipoReporte.clear()
        for etiqueta, clave in self.TIPOS_REPORTES:
            self.interfaz.cmbTipoReporte.addItem(etiqueta, clave)

        self.interfaz.btnGenerar.setIcon(cargar_icono(IMAGENES_SISTEMA["mostrar"]))
        self.interfaz.cmbTipoReporte.currentIndexChanged.connect(
            self.actualizar_controles_segun_reporte
        )
        self.actualizar_controles_segun_reporte()

    def actualizar_controles_segun_reporte(self) -> None:
        clave = self.obtener_clave_reporte()
        usa_fechas = clave in ("promedio_periodo", "comparativo_meta")
        usa_umbral = clave in ("alimentos_calorias", "dias_incumplimiento")
        usa_criterio = clave in ("alimentos_calorias", "ranking_alimentos")
        usa_limite = clave == "ranking_alimentos"

        self.interfaz.dtFechaInicio.setEnabled(usa_fechas)
        self.interfaz.dtFechaFin.setEnabled(usa_fechas)
        self.interfaz.dspnUmbral.setEnabled(usa_umbral)
        self.interfaz.cmbCriterio.setEnabled(usa_criterio)
        self.interfaz.spnLimite.setEnabled(usa_limite)

        self.interfaz.cmbCriterio.clear()
        if clave == "alimentos_calorias":
            self.interfaz.lblUmbral.setText("Calorías mín.:")
            self.interfaz.dspnUmbral.setValue(150.0)
            self.interfaz.lblNutriente.setText("Tipo alimento:")
            self.interfaz.cmbCriterio.addItems(["Todos", "Natural", "Procesado"])
        elif clave == "dias_incumplimiento":
            self.interfaz.lblUmbral.setText("Proteína mín. (g):")
            self.interfaz.dspnUmbral.setValue(90.0)
            self.interfaz.lblNutriente.setText("Criterio:")
        elif clave == "ranking_alimentos":
            self.interfaz.lblUmbral.setText("Umbral:")
            self.interfaz.lblNutriente.setText("Nutriente:")
            for nutriente in Nutriente:
                self.interfaz.cmbCriterio.addItem(nutriente.value, nutriente)
        else:
            self.interfaz.lblUmbral.setText("Umbral:")
            self.interfaz.lblNutriente.setText("Criterio:")

    def obtener_clave_reporte(self) -> str:
        return str(self.interfaz.cmbTipoReporte.currentData())

    def obtener_fechas(self) -> tuple[date, date]:
        f_ini = self.interfaz.dtFechaInicio.date()
        f_fin = self.interfaz.dtFechaFin.date()
        return (
            date(f_ini.year(), f_ini.month(), f_ini.day()),
            date(f_fin.year(), f_fin.month(), f_fin.day()),
        )

    def mostrar_resultados(
        self,
        encabezados: list[str],
        filas: list[list[str]],
        resumen: str,
    ) -> None:
        tabla = self.interfaz.tblResultados
        configurar_tabla_basica(tabla, encabezados)
        tabla.setRowCount(len(filas))
        for indice_fila, fila in enumerate(filas):
            for indice_col, texto in enumerate(fila):
                celda = QTableWidgetItem(texto)
                if indice_col != 1 and len(encabezados) > 2:
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(indice_fila, indice_col, celda)
        self.interfaz.txaResumenReporte.setPlainText(resumen)
