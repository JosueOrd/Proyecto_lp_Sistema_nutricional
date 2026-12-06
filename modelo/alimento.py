"""Jerarquia de alimentos del catalogo nutricional."""

from abc import ABC, abstractmethod

from modelo.consumo_nutricional import ConsumoNutricional
from modelo.excepciones import ErrorValidacion


class Alimento(ABC):
    """Clase abstracta que representa un alimento registrado en el catalogo."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        porcion_referencia_gramos: float,
        aporte_base: ConsumoNutricional,
    ) -> None:
        codigo_limpio = codigo.strip().upper() if isinstance(codigo, str) else ""
        nombre_limpio = " ".join(nombre.strip().split()) if isinstance(nombre, str) else ""

        if not codigo_limpio:
            raise ErrorValidacion("Debe ingresar el código del alimento.")
        if not nombre_limpio or len(nombre_limpio) < 2:
            raise ErrorValidacion("El nombre del alimento debe tener al menos 2 caracteres.")
        if porcion_referencia_gramos <= 0:
            raise ErrorValidacion(
                "La porción de referencia en gramos debe ser mayor que cero."
            )
        if not isinstance(aporte_base, ConsumoNutricional):
            raise ErrorValidacion("El aporte base debe ser un ConsumoNutricional válido.")

        self._codigo = codigo_limpio
        self._nombre = nombre_limpio
        self._porcion_referencia_gramos = round(float(porcion_referencia_gramos), 2)
        self._aporte_base = aporte_base

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def porcion_referencia_gramos(self) -> float:
        return self._porcion_referencia_gramos

    @property
    def aporte_base(self) -> ConsumoNutricional:
        return self._aporte_base

    @abstractmethod
    def calcular_aporte(self, gramos: float) -> ConsumoNutricional:
        """Calcula el aporte nutricional correspondiente a la cantidad en gramos."""

    @abstractmethod
    def tipo_etiqueta(self) -> str:
        """Devuelve el nombre descriptivo del tipo de alimento."""

    @abstractmethod
    def resumen_detalle(self) -> str:
        """Devuelve informacion especifica relevante del alimento."""


class AlimentoNatural(Alimento):
    """Alimento sin procesamiento industrial relevante."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        porcion_referencia_gramos: float,
        aporte_base: ConsumoNutricional,
        grupo_alimento: str,
        origen: str,
    ) -> None:
        super().__init__(codigo, nombre, porcion_referencia_gramos, aporte_base)
        grupo_limpio = (
            " ".join(grupo_alimento.strip().split())
            if isinstance(grupo_alimento, str)
            else ""
        )
        origen_limpio = (
            " ".join(origen.strip().split()) if isinstance(origen, str) else ""
        )
        if not grupo_limpio:
            raise ErrorValidacion("Debe indicar el grupo del alimento natural.")
        if not origen_limpio:
            raise ErrorValidacion("Debe indicar el origen del alimento natural.")

        self._grupo_alimento = grupo_limpio
        self._origen = origen_limpio

    @property
    def grupo_alimento(self) -> str:
        return self._grupo_alimento

    @property
    def origen(self) -> str:
        return self._origen

    def calcular_aporte(self, gramos: float) -> ConsumoNutricional:
        if gramos <= 0:
            raise ErrorValidacion("La cantidad consumida debe ser mayor que cero gramos.")
        factor = gramos / self._porcion_referencia_gramos
        return self._aporte_base.multiplicar_por(factor)

    def tipo_etiqueta(self) -> str:
        return "Natural"

    def resumen_detalle(self) -> str:
        return f"Grupo: {self._grupo_alimento} | Origen: {self._origen}"


class AlimentoProcesado(Alimento):
    """Alimento manufacturado con marca comercial, sodio, azucares y sellos."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        porcion_referencia_gramos: float,
        aporte_base: ConsumoNutricional,
        marca: str,
        sodio_mg: float,
        azucares_anadidos_gramos: float,
        sellos_advertencia: list[str] | None = None,
    ) -> None:
        super().__init__(codigo, nombre, porcion_referencia_gramos, aporte_base)
        marca_limpia = (
            " ".join(marca.strip().split()) if isinstance(marca, str) else ""
        )
        if not marca_limpia:
            raise ErrorValidacion("Debe ingresar la marca del alimento procesado.")
        if sodio_mg < 0:
            raise ErrorValidacion("El contenido de sodio no puede ser negativo.")
        if azucares_anadidos_gramos < 0:
            raise ErrorValidacion("Los azúcares añadidos no pueden ser negativos.")

        self._marca = marca_limpia
        self._sodio_mg = round(float(sodio_mg), 2)
        self._azucares_anadidos_gramos = round(float(azucares_anadidos_gramos), 2)
        lista_sellos = sellos_advertencia if sellos_advertencia is not None else []
        self._sellos_advertencia = list(
            filter(bool, map(lambda sello: str(sello).strip(), lista_sellos))
        )

    @property
    def marca(self) -> str:
        return self._marca

    @property
    def sodio_mg(self) -> float:
        return self._sodio_mg

    @property
    def azucares_anadidos_gramos(self) -> float:
        return self._azucares_anadidos_gramos

    @property
    def sellos_advertencia(self) -> list[str]:
        return list(self._sellos_advertencia)

    def calcular_aporte(self, gramos: float) -> ConsumoNutricional:
        if gramos <= 0:
            raise ErrorValidacion("La cantidad consumida debe ser mayor que cero gramos.")
        factor = gramos / self._porcion_referencia_gramos
        return self._aporte_base.multiplicar_por(factor)

    def tipo_etiqueta(self) -> str:
        return "Procesado"

    def resumen_detalle(self) -> str:
        sellos = (
            ", ".join(self._sellos_advertencia)
            if self._sellos_advertencia
            else "Sin sellos"
        )
        return (
            f"Marca: {self._marca} | Sodio: {self._sodio_mg:.1f} mg | "
            f"Azúcares: {self._azucares_anadidos_gramos:.1f} g | Sellos: {sellos}"
        )
