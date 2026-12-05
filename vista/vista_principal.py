"""Vista principal del sistema NutriCore."""

from PyQt6.QtWidgets import QMainWindow

from modelo.rutas import IMAGENES_SISTEMA
from ventanas.ventana_principal import Ui_VentanaPrincipal
from vista.utilidades_vista import (
    asignar_imagen_etiqueta,
    cargar_icono,
    centrar_ventana,
)


class VistaPrincipal(QMainWindow):
    """Ventana principal con menu, barra de herramientas y resumen nutricional."""

    def __init__(self) -> None:
        super().__init__()
        self.interfaz = Ui_VentanaPrincipal()
        self.interfaz.setupUi(self)
        self._configurar_recursos()
        centrar_ventana(self)
        self.actualizar_estado("Sistema listo.")

    def _configurar_recursos(self) -> None:
        self.setWindowIcon(cargar_icono(IMAGENES_SISTEMA["logo"]))
        asignar_imagen_etiqueta(
            self.interfaz.lblLogo,
            IMAGENES_SISTEMA["logo"],
            300,
            200,
            "NutriCore",
        )

        icono_registrar = cargar_icono(IMAGENES_SISTEMA["registrar"])
        icono_listar = cargar_icono(IMAGENES_SISTEMA["listar"])
        icono_mostrar = cargar_icono(IMAGENES_SISTEMA["mostrar"])
        icono_acerca = cargar_icono(IMAGENES_SISTEMA["acerca_de"])

        self.interfaz.actRegistrarAlimento.setIcon(icono_registrar)
        self.interfaz.actRegistrarConsumo.setIcon(icono_registrar)

        self.interfaz.actListarAlimentos.setIcon(icono_listar)
        self.interfaz.actAbrirReportes.setIcon(icono_listar)

        self.interfaz.actMiPerfilObjetivo.setIcon(icono_mostrar)
        self.interfaz.actAcercaDe.setIcon(icono_acerca)

        self.interfaz.btnIrConsumo.setIcon(icono_registrar)
        self.interfaz.btnIrAlimentos.setIcon(icono_listar)
        self.interfaz.btnIrObjetivo.setIcon(icono_mostrar)
        self.interfaz.btnIrReportes.setIcon(icono_listar)

    def actualizar_estado(self, mensaje: str) -> None:
        self.interfaz.barraEstado.showMessage(mensaje)

    def mostrar_resumen(
        self,
        texto_persona: str,
        texto_objetivo: str,
        texto_tmb: str,
        texto_get: str,
        texto_meta: str,
        texto_hoy: str,
    ) -> None:
        self.interfaz.lblPersonaValor.setText(texto_persona)
        self.interfaz.lblObjetivoValor.setText(texto_objetivo)
        self.interfaz.lblTmbValor.setText(texto_tmb)
        self.interfaz.lblGetValor.setText(texto_get)
        self.interfaz.lblMetaValor.setText(texto_meta)
        self.interfaz.lblHoyValor.setText(texto_hoy)
