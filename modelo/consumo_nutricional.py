"""Modelo inmutable de valores nutricionales y sus operaciones."""

from modelo.enumeraciones import Nutriente
from modelo.excepciones import ErrorValidacion


class ConsumoNutricional:
    """Representa un aporte o consumo de calorias y macronutrientes."""

    def __init__(
        self,
        calorias: float = 0.0,
        proteinas: float = 0.0,
        carbohidratos: float = 0.0,
        grasas: float = 0.0,
    ) -> None:
        valores = (calorias, proteinas, carbohidratos, grasas)
        if any(valor < 0 for valor in valores):
            raise ErrorValidacion(
                "Los valores nutricionales no pueden ser negativos."
            )
        self._calorias = round(float(calorias), 2)
        self._proteinas = round(float(proteinas), 2)
        self._carbohidratos = round(float(carbohidratos), 2)
        self._grasas = round(float(grasas), 2)

    @classmethod
    def cero(cls) -> "ConsumoNutricional":
        """Devuelve una instancia neutra con todos los nutrientes en cero."""
        return cls(0.0, 0.0, 0.0, 0.0)

    @property
    def calorias(self) -> float:
        return self._calorias

    @property
    def proteinas(self) -> float:
        return self._proteinas

    @property
    def carbohidratos(self) -> float:
        return self._carbohidratos

    @property
    def grasas(self) -> float:
        return self._grasas

    def sumar(self, otro: "ConsumoNutricional") -> "ConsumoNutricional":
        """Retorna un nuevo ConsumoNutricional con la suma de ambos aportes."""
        if not isinstance(otro, ConsumoNutricional):
            raise ErrorValidacion(
                "Solo se puede sumar otro objeto de tipo ConsumoNutricional."
            )
        return ConsumoNutricional(
            calorias=self._calorias + otro.calorias,
            proteinas=self._proteinas + otro.proteinas,
            carbohidratos=self._carbohidratos + otro.carbohidratos,
            grasas=self._grasas + otro.grasas,
        )

    def multiplicar_por(self, factor: float) -> "ConsumoNutricional":
        """Retorna un nuevo ConsumoNutricional escalado por el factor indicado."""
        if factor < 0:
            raise ErrorValidacion("El factor de multiplicación no puede ser negativo.")
        return ConsumoNutricional(
            calorias=self._calorias * factor,
            proteinas=self._proteinas * factor,
            carbohidratos=self._carbohidratos * factor,
            grasas=self._grasas * factor,
        )

    def obtener_valor(self, nutriente: Nutriente) -> float:
        """Obtiene el valor numerico del nutriente solicitado."""
        mapa_nutrientes = {
            Nutriente.CALORIAS: self._calorias,
            Nutriente.PROTEINAS: self._proteinas,
            Nutriente.CARBOHIDRATOS: self._carbohidratos,
            Nutriente.GRASAS: self._grasas,
        }
        return mapa_nutrientes[nutriente]

    def __add__(self, otro: "ConsumoNutricional") -> "ConsumoNutricional":
        return self.sumar(otro)

    def __repr__(self) -> str:
        return (
            f"ConsumoNutricional(calorias={self._calorias}, "
            f"proteinas={self._proteinas}, carbohidratos={self._carbohidratos}, "
            f"grasas={self._grasas})"
        )
