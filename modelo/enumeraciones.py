"""Enumeraciones del dominio nutricional."""

from enum import Enum


class TipoComida(Enum):
    """Momentos del dia en que se registran comidas."""

    DESAYUNO = "Desayuno"
    ALMUERZO = "Almuerzo"
    CENA = "Cena"
    MERIENDA = "Merienda"

    @classmethod
    def desde_texto(cls, texto: str) -> "TipoComida":
        """Obtiene el miembro de TipoComida a partir de su etiqueta legible."""
        texto_limpio = texto.strip().lower()
        for tipo in cls:
            if tipo.value.lower() == texto_limpio or tipo.name.lower() == texto_limpio:
                return tipo
        raise ValueError(f"Tipo de comida no reconocido: {texto}")


class Nutriente(Enum):
    """Nutrientes principales evaluados en cada alimento y consumo."""

    CALORIAS = "Calorías"
    PROTEINAS = "Proteínas"
    CARBOHIDRATOS = "Carbohidratos"
    GRASAS = "Grasas"

    @property
    def unidad(self) -> str:
        """Devuelve la unidad de medida del nutriente."""
        return "kcal" if self == Nutriente.CALORIAS else "g"

    @classmethod
    def desde_texto(cls, texto: str) -> "Nutriente":
        """Obtiene el miembro de Nutriente a partir de su etiqueta."""
        texto_limpio = texto.strip().lower()
        for nutriente in cls:
            if nutriente.value.lower() == texto_limpio or nutriente.name.lower() == texto_limpio:
                return nutriente
        raise ValueError(f"Nutriente no reconocido: {texto}")


class RolUsuario(Enum):
    """Roles de acceso dentro del sistema NutriCore."""

    USUARIO = "Usuario"
    ADMINISTRADOR = "Administrador"


class NivelActividad(Enum):
    """Niveles de actividad fisica con su factor multiplicador."""

    SEDENTARIO = ("Sedentario (poco o ningún ejercicio)", 1.2)
    LIGERO = ("Ligero (1 a 3 días por semana)", 1.375)
    MODERADO = ("Moderado (3 a 5 días por semana)", 1.55)
    ACTIVO = ("Activo (6 a 7 días por semana)", 1.725)
    MUY_ACTIVO = ("Muy activo (entrenamiento intenso)", 1.9)

    @property
    def etiqueta(self) -> str:
        """Descripcion legible del nivel de actividad."""
        return self.value[0]

    @property
    def factor(self) -> float:
        """Factor numerico aplicado sobre la tasa metabolica basal."""
        return self.value[1]

    @classmethod
    def desde_factor(cls, factor: float) -> "NivelActividad":
        """Encuentra el nivel cuyo factor sea mas cercano al valor indicado."""
        return min(cls, key=lambda nivel: abs(nivel.factor - factor))
