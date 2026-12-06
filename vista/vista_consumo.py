"""Vista para registrar el consumo diario y consultar el historial."""

from datetime import date

from PyQt6.QtCore import QDate, QLocale, Qt
from PyQt6.QtWidgets import QDialog, QTableWidgetItem, QWidget

from modelo.alimento import Alimento
from modelo.enumeraciones import TipoComida
from modelo.registro_alimentacion import RegistroDiario
from modelo.rutas import IMAGENES_SISTEMA
from ventanas.frm_consumo import Ui_frmConsumo
from vista.utilidades_vista import (
    cargar_icono,
    centrar_ventana,
    configurar_tabla_basica,
)


class VistaConsumo(QDialog):
    """Formulario transaccional para comidas diarias e historial nutricional."""

    def __init__(self, padre: QWidget | None = None) -> None:
        super().__init__(padre)
        self.interfaz = Ui_frmConsumo()
        self.interfaz.setupUi(self)
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))
        self._configurar_controles()
        centrar_ventana(self)

    def _configurar_controles(self) -> None:
        self.interfaz.dtFecha.setLocale(
            QLocale(QLocale.Language.Spanish, QLocale.Country.Ecuador)
        )
        self.interfaz.dtFecha.setDisplayFormat("dd/MM/yyyy")
        self.interfaz.dtFecha.setCalendarPopup(True)
        self.interfaz.dtFecha.setDate(QDate.currentDate())

        self.interfaz.cmbTipoComida.clear()
        for tipo in TipoComida:
            self.interfaz.cmbTipoComida.addItem(tipo.value, tipo)

        configurar_tabla_basica(
            self.interfaz.tblDetalleComida,
            [
                "Momento",
                "Código",
                "Alimento",
                "Gramos",
                "Calorías",
                "Proteínas",
                "Carbohidratos",
                "Grasas",
            ],
        )
        configurar_tabla_basica(
            self.interfaz.tblHistorialDias,
            ["Fecha", "Peso (kg)", "Calorías", "Estado"],
        )
        self.interfaz.btnAgregarItem.setIcon(cargar_icono(IMAGENES_SISTEMA["registrar"]))

    def cargar_catalogo_alimentos(self, alimentos: list[Alimento]) -> None:
        self.interfaz.cmbAlimento.clear()
        for alimento in alimentos:
            aporte = alimento.aporte_base
            etiqueta = (
                f"{alimento.nombre} ({aporte.calorias:.0f} kcal | "
                f"Prot: {aporte.proteinas:.1f} g | "
                f"Carb: {aporte.carbohidratos:.1f} g | "
                f"Grasas: {aporte.grasas:.1f} g / "
                f"{alimento.porcion_referencia_gramos:.0f} g)"
            )
            self.interfaz.cmbAlimento.addItem(etiqueta, alimento.codigo)

    def obtener_fecha_seleccionada(self) -> date:
        fecha_qt = self.interfaz.dtFecha.date()
        return date(fecha_qt.year(), fecha_qt.month(), fecha_qt.day())

    def establecer_fecha(self, fecha: date) -> None:
        self.interfaz.dtFecha.setDate(QDate(fecha.year, fecha.month, fecha.day))

    def cargar_detalle_dia(
        self,
        registro: RegistroDiario | None,
        peso_defecto: float,
    ) -> None:
        tabla = self.interfaz.tblDetalleComida
        filas_datos: list[tuple[str, str, str, float, float, float, float, float]] = []

        if registro is not None:
            self.interfaz.dspnPesoDia.setValue(registro.peso_registrado_kg)
            for comida in registro.comidas:
                for elemento in comida.items:
                    aporte = elemento.calcular_aporte_nutricional()
                    filas_datos.append(
                        (
                            comida.tipo.value,
                            elemento.alimento.codigo,
                            elemento.alimento.nombre,
                            elemento.cantidad_gramos,
                            aporte.calorias,
                            aporte.proteinas,
                            aporte.carbohidratos,
                            aporte.grasas,
                        )
                    )
        else:
            self.interfaz.dspnPesoDia.setValue(peso_defecto)

        tabla.setRowCount(len(filas_datos))
        for fila, datos in enumerate(filas_datos):
            valores = [
                datos[0],
                datos[1],
                datos[2],
                f"{datos[3]:.1f}",
                f"{datos[4]:.1f}",
                f"{datos[5]:.1f}",
                f"{datos[6]:.1f}",
                f"{datos[7]:.1f}",
            ]
            for columna, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                if columna != 2:
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(fila, columna, celda)

    def cargar_historial(
        self,
        registros_evaluados: list[tuple[RegistroDiario, bool]],
    ) -> None:
        tabla = self.interfaz.tblHistorialDias
        tabla.setRowCount(len(registros_evaluados))
        for fila, (registro, cumplido) in enumerate(registros_evaluados):
            total = registro.calcular_total_dia()
            valores = [
                registro.fecha.strftime("%d/%m/%Y"),
                f"{registro.peso_registrado_kg:.1f}",
                f"{total.calorias:.0f}",
                "Cumplido" if cumplido else "Pendiente",
            ]
            for columna, texto in enumerate(valores):
                celda = QTableWidgetItem(texto)
                celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(fila, columna, celda)

    def obtener_item_seleccionado(self) -> tuple[TipoComida, str, float] | None:
        fila = self.interfaz.tblDetalleComida.currentRow()
        if fila < 0:
            return None
        momento = self.interfaz.tblDetalleComida.item(fila, 0)
        codigo = self.interfaz.tblDetalleComida.item(fila, 1)
        gramos = self.interfaz.tblDetalleComida.item(fila, 3)
        if momento is None or codigo is None or gramos is None:
            return None
        return (
            TipoComida.desde_texto(momento.text()),
            codigo.text().strip(),
            float(gramos.text()),
        )

    def obtener_fecha_historial_seleccionada(self) -> date | None:
        fila = self.interfaz.tblHistorialDias.currentRow()
        if fila < 0:
            return None
        celda = self.interfaz.tblHistorialDias.item(fila, 0)
        if celda is None:
            return None
        partes = celda.text().strip().split("/")
        if len(partes) != 3:
            return None
        return date(int(partes[2]), int(partes[1]), int(partes[0]))
