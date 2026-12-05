"""Controlador para configurar objetivos nutricionales y evaluar cumplimiento."""

from datetime import date

from PyQt6.QtWidgets import QWidget

from modelo.excepciones import ErrorNutricore
from modelo.objetivo_nutricional import EvaluacionObjetivo, ObjetivoNutricional
from modelo.persona import Persona
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_objetivo import VistaObjetivo


class ControladorObjetivo:
    """Gestiona la asignacion de objetivos y evaluacion diaria."""

    def __init__(self, sistema: SistemaNutricional) -> None:
        self._sistema = sistema

    def asignar_objetivo(
        self,
        persona: Persona,
        objetivo: ObjetivoNutricional,
    ) -> None:
        persona.asignar_objetivo(objetivo)
        self._sistema.guardar_estado()

    def evaluar_fecha(self, persona: Persona, fecha: date) -> EvaluacionObjetivo:
        return persona.evaluar_dia(fecha)

    def abrir_ventana_objetivo(
        self,
        padre: QWidget | None = None,
        al_cambiar_estado=None,
    ) -> None:
        persona = self._sistema.usuario_activo
        if persona is None:
            mostrar_advertencia(
                padre,
                "Sin sesion activa",
                "Debe seleccionar o autenticar una persona primero.",
            )
            return

        dialogo = VistaObjetivo(padre)
        dialogo.cargar_persona(persona)

        def evaluar() -> None:
            fecha = dialogo.obtener_fecha_evaluacion()
            try:
                evaluacion = self.evaluar_fecha(persona, fecha)
                dialogo.mostrar_evaluacion(fecha, evaluacion)
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al evaluar", str(error))

        def guardar_objetivo() -> None:
            try:
                nuevo_objetivo = dialogo.obtener_objetivo_configurado()
                self.asignar_objetivo(persona, nuevo_objetivo)
                dialogo.cargar_persona(persona)
                evaluar()
                mostrar_informacion(
                    dialogo,
                    "Objetivo actualizado",
                    "Las metas nutricionales fueron recalculadas y guardadas.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado("Objetivo nutricional actualizado.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al configurar objetivo", str(error))

        dialogo.interfaz.btnGuardarObjetivo.clicked.connect(guardar_objetivo)
        dialogo.interfaz.btnEvaluarDia.clicked.connect(evaluar)
        dialogo.interfaz.dtFechaEvaluacion.dateChanged.connect(lambda _: evaluar())
        dialogo.interfaz.btnCerrar.clicked.connect(dialogo.close)

        evaluar()
        dialogo.exec()
