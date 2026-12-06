"""Utilidades comunes para las vistas PyQt6 de NutriCore."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication, QIcon, QPixmap
from PyQt6.QtWidgets import QHeaderView, QLabel, QMessageBox, QTableWidget, QWidget

from modelo.rutas import obtener_ruta_imagen


def cargar_icono(nombre_imagen: str) -> QIcon:
    """Carga un QIcon usando la ruta absoluta dentro de la carpeta imagenes."""
    ruta = obtener_ruta_imagen(nombre_imagen)
    if ruta.exists() and ruta.is_file():
        icono = QIcon(str(ruta))
        if not icono.isNull():
            return icono
    return QIcon()


def cargar_pixmap(nombre_imagen: str) -> QPixmap:
    """Carga un QPixmap usando la ruta absoluta dentro de la carpeta imagenes."""
    ruta = obtener_ruta_imagen(nombre_imagen)
    if ruta.exists() and ruta.is_file():
        imagen = QPixmap(str(ruta))
        if not imagen.isNull():
            return imagen
    return QPixmap()


def asignar_imagen_etiqueta(
    etiqueta: QLabel,
    nombre_imagen: str,
    ancho: int,
    alto: int,
    texto_alternativo: str = "NutriCore",
) -> None:
    """Asigna una imagen escalada a un QLabel con respaldo seguro si aun no existe."""
    imagen = cargar_pixmap(nombre_imagen)
    if not imagen.isNull():
        etiqueta.setPixmap(
            imagen.scaled(
                ancho,
                alto,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        etiqueta.setText("")
    else:
        etiqueta.setPixmap(QPixmap())
        etiqueta.setText(texto_alternativo)


def centrar_ventana(ventana: QWidget) -> None:
    """Centra la ventana en el area disponible de la pantalla principal."""
    pantalla = QGuiApplication.primaryScreen()
    if pantalla is None:
        return
    area = pantalla.availableGeometry()
    marco = ventana.frameGeometry()
    marco.moveCenter(area.center())
    ventana.move(marco.topLeft())


def configurar_tabla_basica(tabla: QTableWidget, encabezados: list[str]) -> None:
    """Configura columnas, seleccion por fila y solo lectura en una tabla."""
    tabla.setColumnCount(len(encabezados))
    tabla.setHorizontalHeaderLabels(encabezados)
    tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    tabla.setAlternatingRowColors(True)
    cabecera = tabla.horizontalHeader()
    if cabecera is not None:
        cabecera.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        cabecera.setStretchLastSection(True)


def _mostrar_dialogo(
    padre: QWidget | None,
    icono: QMessageBox.Icon,
    titulo: str,
    mensaje: str,
) -> None:
    cuadro = QMessageBox(padre)
    cuadro.setIcon(icono)
    cuadro.setWindowTitle(titulo)
    cuadro.setText(mensaje)
    cuadro.addButton("Aceptar", QMessageBox.ButtonRole.AcceptRole)
    cuadro.exec()


def mostrar_informacion(padre: QWidget | None, titulo: str, mensaje: str) -> None:
    _mostrar_dialogo(padre, QMessageBox.Icon.Information, titulo, mensaje)


def mostrar_advertencia(padre: QWidget | None, titulo: str, mensaje: str) -> None:
    _mostrar_dialogo(padre, QMessageBox.Icon.Warning, titulo, mensaje)


def mostrar_error(padre: QWidget | None, titulo: str, mensaje: str) -> None:
    _mostrar_dialogo(padre, QMessageBox.Icon.Critical, titulo, mensaje)


def confirmar_accion(padre: QWidget | None, titulo: str, mensaje: str) -> bool:
    cuadro = QMessageBox(padre)
    cuadro.setIcon(QMessageBox.Icon.Question)
    cuadro.setWindowTitle(titulo)
    cuadro.setText(mensaje)
    boton_si = cuadro.addButton("Sí", QMessageBox.ButtonRole.YesRole)
    boton_no = cuadro.addButton("No", QMessageBox.ButtonRole.NoRole)
    cuadro.setDefaultButton(boton_no)
    cuadro.exec()
    return cuadro.clickedButton() == boton_si
