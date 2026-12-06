"""Objetivos nutricionales y evaluacion de cumplimiento."""

from abc import ABC, abstractmethod

from modelo.consumo_nutricional import ConsumoNutricional
from modelo.enumeraciones import Nutriente
from modelo.excepciones import ErrorValidacion


class EvaluacionObjetivo:
    """Resultado de comparar el consumo real contra las metas establecidas."""

    def __init__(
        self,
        cumplido: bool,
        porcentajes_cumplimiento: dict[Nutriente, float],
        observaciones: list[str],
    ) -> None:
        self._cumplido = bool(cumplido)
        self._porcentajes_cumplimiento = dict(porcentajes_cumplimiento)
        self._observaciones = list(observaciones)

    @property
    def cumplido(self) -> bool:
        return self._cumplido

    @property
    def porcentajes_cumplimiento(self) -> dict[Nutriente, float]:
        return dict(self._porcentajes_cumplimiento)

    @property
    def observaciones(self) -> list[str]:
        return list(self._observaciones)

    def obtener_porcentaje(self, nutriente: Nutriente) -> float:
        """Devuelve el porcentaje de cumplimiento del nutriente indicado."""
        return self._porcentajes_cumplimiento.get(nutriente, 0.0)


class ObjetivoNutricional(ABC):
    """Clase base abstracta para calcular metas y evaluar el cumplimiento diario."""

    def __init__(self) -> None:
        self._calorias_objetivo = 0.0
        self._proteinas_objetivo = 0.0
        self._carbohidratos_objetivo = 0.0
        self._grasas_objetivo = 0.0

    @property
    def calorias_objetivo(self) -> float:
        return self._calorias_objetivo

    @property
    def proteinas_objetivo(self) -> float:
        return self._proteinas_objetivo

    @property
    def carbohidratos_objetivo(self) -> float:
        return self._carbohidratos_objetivo

    @property
    def grasas_objetivo(self) -> float:
        return self._grasas_objetivo

    def _asignar_metas_desde_distribucion(
        self,
        calorias_meta: float,
        proporcion_proteinas: float,
        proporcion_carbohidratos: float,
        proporcion_grasas: float,
    ) -> None:
        """Calcula gramos diarios de cada macronutriente a partir de calorias meta."""
        calorias_seguras = max(1200.0, round(float(calorias_meta), 2))
        self._calorias_objetivo = calorias_seguras
        self._proteinas_objetivo = round((calorias_seguras * proporcion_proteinas) / 4.0, 2)
        self._carbohidratos_objetivo = round(
            (calorias_seguras * proporcion_carbohidratos) / 4.0, 2
        )
        self._grasas_objetivo = round((calorias_seguras * proporcion_grasas) / 9.0, 2)

    def _calcular_porcentajes(self, consumo: ConsumoNutricional) -> dict[Nutriente, float]:
        """Calcula el porcentaje alcanzado para cada nutriente."""
        metas = {
            Nutriente.CALORIAS: self._calorias_objetivo,
            Nutriente.PROTEINAS: self._proteinas_objetivo,
            Nutriente.CARBOHIDRATOS: self._carbohidratos_objetivo,
            Nutriente.GRASAS: self._grasas_objetivo,
        }
        return {
            nutriente: round(
                (consumo.obtener_valor(nutriente) / meta) * 100.0, 2
            )
            if meta > 0
            else 0.0
            for nutriente, meta in metas.items()
        }

    def _evaluar_con_tolerancia(
        self,
        consumo: ConsumoNutricional,
        min_cal_pct: float,
        max_cal_pct: float,
        min_prot_pct: float,
        mensaje_exito: str,
    ) -> EvaluacionObjetivo:
        """Evalua cumplimiento y detecta situaciones relevantes segun tolerancias."""
        if self._calorias_objetivo <= 0:
            raise ErrorValidacion(
                "Las metas del objetivo aún no han sido calculadas."
            )

        porcentajes = self._calcular_porcentajes(consumo)
        observaciones: list[str] = []

        pct_cal = porcentajes[Nutriente.CALORIAS]
        pct_prot = porcentajes[Nutriente.PROTEINAS]
        pct_carb = porcentajes[Nutriente.CARBOHIDRATOS]
        pct_grasas = porcentajes[Nutriente.GRASAS]

        if consumo.calorias == 0:
            observaciones.append("No se registraron alimentos consumidos en el día.")
        else:
            if pct_cal < min_cal_pct:
                observaciones.append(
                    f"Ingesta calórica por debajo del mínimo recomendado: "
                    f"{consumo.calorias:.1f} / {self._calorias_objetivo:.1f} kcal ({pct_cal:.1f}% de la meta)."
                )
            elif pct_cal > max_cal_pct:
                observaciones.append(
                    f"Exceso calórico diario: "
                    f"{consumo.calorias:.1f} / {self._calorias_objetivo:.1f} kcal ({pct_cal:.1f}% de la meta)."
                )

            if pct_prot < min_prot_pct:
                observaciones.append(
                    f"Aporte insuficiente de proteínas: "
                    f"{consumo.proteinas:.1f} / {self._proteinas_objetivo:.1f} g ({pct_prot:.1f}% de la meta)."
                )

            if pct_carb > 120.0:
                observaciones.append(
                    f"Consumo elevado de carbohidratos: "
                    f"{consumo.carbohidratos:.1f} / {self._carbohidratos_objetivo:.1f} g ({pct_carb:.1f}% de la meta)."
                )

            if pct_grasas > 120.0:
                observaciones.append(
                    f"Consumo elevado de grasas: "
                    f"{consumo.grasas:.1f} / {self._grasas_objetivo:.1f} g ({pct_grasas:.1f}% de la meta)."
                )

        cumplido = (
            consumo.calorias > 0
            and min_cal_pct <= pct_cal <= max_cal_pct
            and pct_prot >= min_prot_pct
        )
        if cumplido and not observaciones:
            observaciones.append(mensaje_exito)

        return EvaluacionObjetivo(
            cumplido=cumplido,
            porcentajes_cumplimiento=porcentajes,
            observaciones=observaciones,
        )

    @abstractmethod
    def nombre_objetivo(self) -> str:
        """Devuelve el nombre legible del objetivo."""

    @abstractmethod
    def calcular_metas(self, gasto_energetico: float) -> None:
        """Calcula las metas diarias segun el gasto energetico total."""

    @abstractmethod
    def evaluar_cumplimiento(self, consumo: ConsumoNutricional) -> EvaluacionObjetivo:
        """Evalua el cumplimiento del objetivo para un consumo dado."""


class PerdidaPeso(ObjetivoNutricional):
    """Objetivo orientado a un deficit calorico controlado con proteina alta."""

    def __init__(self, deficit_calorico_diario: float = 400.0) -> None:
        super().__init__()
        if not (100.0 <= deficit_calorico_diario <= 1000.0):
            raise ErrorValidacion(
                "El déficit calórico diario debe estar entre 100 y 1000 kcal."
            )
        self._deficit_calorico_diario = round(float(deficit_calorico_diario), 2)

    @property
    def deficit_calorico_diario(self) -> float:
        return self._deficit_calorico_diario

    def nombre_objetivo(self) -> str:
        return f"Pérdida de peso (-{self._deficit_calorico_diario:.0f} kcal)"

    def calcular_metas(self, gasto_energetico: float) -> None:
        if gasto_energetico <= 0:
            raise ErrorValidacion("El gasto energético debe ser mayor que cero.")
        calorias_meta = gasto_energetico - self._deficit_calorico_diario
        self._asignar_metas_desde_distribucion(calorias_meta, 0.30, 0.40, 0.30)

    def evaluar_cumplimiento(self, consumo: ConsumoNutricional) -> EvaluacionObjetivo:
        return self._evaluar_con_tolerancia(
            consumo=consumo,
            min_cal_pct=85.0,
            max_cal_pct=105.0,
            min_prot_pct=90.0,
            mensaje_exito="Cumplió el déficit calórico y proteína objetivo para pérdida de peso.",
        )


class GananciaMasa(ObjetivoNutricional):
    """Objetivo orientado a un superavit calorico controlado."""

    def __init__(self, superavit_calorico_diario: float = 350.0) -> None:
        super().__init__()
        if not (100.0 <= superavit_calorico_diario <= 1000.0):
            raise ErrorValidacion(
                "El superávit calórico diario debe estar entre 100 y 1000 kcal."
            )
        self._superavit_calorico_diario = round(float(superavit_calorico_diario), 2)

    @property
    def superavit_calorico_diario(self) -> float:
        return self._superavit_calorico_diario

    def nombre_objetivo(self) -> str:
        return f"Ganancia de masa (+{self._superavit_calorico_diario:.0f} kcal)"

    def calcular_metas(self, gasto_energetico: float) -> None:
        if gasto_energetico <= 0:
            raise ErrorValidacion("El gasto energético debe ser mayor que cero.")
        calorias_meta = gasto_energetico + self._superavit_calorico_diario
        self._asignar_metas_desde_distribucion(calorias_meta, 0.28, 0.47, 0.25)

    def evaluar_cumplimiento(self, consumo: ConsumoNutricional) -> EvaluacionObjetivo:
        return self._evaluar_con_tolerancia(
            consumo=consumo,
            min_cal_pct=95.0,
            max_cal_pct=115.0,
            min_prot_pct=90.0,
            mensaje_exito="Cumplió el superávit calórico y aporte proteico para ganancia de masa.",
        )


class Mantenimiento(ObjetivoNutricional):
    """Objetivo orientado al equilibrio energetico diario."""

    def nombre_objetivo(self) -> str:
        return "Mantenimiento"

    def calcular_metas(self, gasto_energetico: float) -> None:
        if gasto_energetico <= 0:
            raise ErrorValidacion("El gasto energético debe ser mayor que cero.")
        self._asignar_metas_desde_distribucion(gasto_energetico, 0.25, 0.45, 0.30)

    def evaluar_cumplimiento(self, consumo: ConsumoNutricional) -> EvaluacionObjetivo:
        return self._evaluar_con_tolerancia(
            consumo=consumo,
            min_cal_pct=90.0,
            max_cal_pct=110.0,
            min_prot_pct=85.0,
            mensaje_exito="Cumplió el balance calórico y de macronutrientes de mantenimiento.",
        )
