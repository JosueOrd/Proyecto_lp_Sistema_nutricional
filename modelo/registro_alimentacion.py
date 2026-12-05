"""Entidades de registro diario, comidas y porciones consumidas."""

from datetime import date
from functools import reduce

from modelo.alimento import Alimento
from modelo.consumo_nutricional import ConsumoNutricional
from modelo.enumeraciones import TipoComida
from modelo.excepciones import ErrorValidacion


class ItemConsumo:
    """Representa una porcion de un alimento dentro de una comida."""

    def __init__(self, alimento: Alimento, cantidad_gramos: float) -> None:
        if not isinstance(alimento, Alimento):
            raise ErrorValidacion("Debe seleccionar un alimento valido.")
        if cantidad_gramos <= 0:
            raise ErrorValidacion("La cantidad en gramos debe ser mayor que cero.")

        self._alimento = alimento
        self._cantidad_gramos = round(float(cantidad_gramos), 2)

    @property
    def alimento(self) -> Alimento:
        return self._alimento

    @property
    def cantidad_gramos(self) -> float:
        return self._cantidad_gramos

    @cantidad_gramos.setter
    def cantidad_gramos(self, cantidad: float) -> None:
        if cantidad <= 0:
            raise ErrorValidacion("La cantidad en gramos debe ser mayor que cero.")
        self._cantidad_gramos = round(float(cantidad), 2)

    def calcular_aporte_nutricional(self) -> ConsumoNutricional:
        """Calcula el aporte nutricional segun la cantidad de gramos consumida."""
        return self._alimento.calcular_aporte(self._cantidad_gramos)


class Comida:
    """Agrupa los alimentos consumidos en un momento del dia."""

    def __init__(
        self,
        codigo: str,
        tipo: TipoComida,
        items: list[ItemConsumo] | None = None,
    ) -> None:
        codigo_limpio = codigo.strip() if isinstance(codigo, str) else ""
        if not codigo_limpio:
            raise ErrorValidacion("La comida requiere un codigo identificador.")
        if not isinstance(tipo, TipoComida):
            raise ErrorValidacion("Debe indicar un tipo de comida valido.")

        self._codigo = codigo_limpio
        self._tipo = tipo
        self._items: list[ItemConsumo] = list(items) if items else []

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def tipo(self) -> TipoComida:
        return self._tipo

    @property
    def items(self) -> list[ItemConsumo]:
        return list(self._items)

    def agregar_item(self, elemento: ItemConsumo) -> None:
        """Agrega un elemento de consumo; si el alimento ya existe, suma los gramos."""
        if not isinstance(elemento, ItemConsumo):
            raise ErrorValidacion("Elemento de consumo invalido.")

        for existente in self._items:
            if existente.alimento.codigo == elemento.alimento.codigo:
                existente.cantidad_gramos = (
                    existente.cantidad_gramos + elemento.cantidad_gramos
                )
                return
        self._items.append(elemento)

    def actualizar_item(self, codigo_alimento: str, cantidad_gramos: float) -> None:
        """Actualiza la cantidad en gramos de un alimento dentro de la comida."""
        for existente in self._items:
            if existente.alimento.codigo == codigo_alimento:
                existente.cantidad_gramos = cantidad_gramos
                return
        raise ErrorValidacion(
            f"No se encontro el alimento {codigo_alimento} en esta comida."
        )

    def eliminar_item(self, codigo_alimento: str) -> None:
        """Elimina un alimento de la comida por su codigo."""
        cantidad_previa = len(self._items)
        self._items = list(
            filter(lambda item: item.alimento.codigo != codigo_alimento, self._items)
        )
        if len(self._items) == cantidad_previa:
            raise ErrorValidacion(
                f"No se encontro el alimento {codigo_alimento} para eliminar."
            )

    def calcular_total_comida(self) -> ConsumoNutricional:
        """Suma funcionalmente el aporte nutricional de todos los elementos."""
        aportes = map(lambda item: item.calcular_aporte_nutricional(), self._items)
        return reduce(
            lambda acumulado, aporte: acumulado.sumar(aporte),
            aportes,
            ConsumoNutricional.cero(),
        )


class RegistroDiario:
    """Agrupa las comidas y el peso registrado de una persona en una fecha."""

    def __init__(
        self,
        codigo: str,
        fecha: date,
        peso_registrado_kg: float,
        comidas: list[Comida] | None = None,
    ) -> None:
        codigo_limpio = codigo.strip() if isinstance(codigo, str) else ""
        if not codigo_limpio:
            raise ErrorValidacion("El registro diario requiere un codigo valido.")
        if not isinstance(fecha, date):
            raise ErrorValidacion("La fecha del registro debe ser valida.")
        if peso_registrado_kg <= 0:
            raise ErrorValidacion("El peso registrado debe ser mayor que cero.")

        self._codigo = codigo_limpio
        self._fecha = fecha
        self._peso_registrado_kg = round(float(peso_registrado_kg), 2)
        self._comidas: list[Comida] = list(comidas) if comidas else []

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def fecha(self) -> date:
        return self._fecha

    @property
    def peso_registrado_kg(self) -> float:
        return self._peso_registrado_kg

    @peso_registrado_kg.setter
    def peso_registrado_kg(self, peso: float) -> None:
        if peso <= 0:
            raise ErrorValidacion("El peso registrado debe ser mayor que cero.")
        self._peso_registrado_kg = round(float(peso), 2)

    @property
    def comidas(self) -> list[Comida]:
        return list(self._comidas)

    def obtener_comida_por_tipo(self, tipo: TipoComida) -> Comida | None:
        """Busca la comida correspondiente al momento del dia indicado."""
        coincidencias = list(filter(lambda comida: comida.tipo == tipo, self._comidas))
        return coincidencias[0] if coincidencias else None

    def agregar_comida(self, comida: Comida) -> None:
        """Agrega o fusiona una comida en el registro del dia."""
        if not isinstance(comida, Comida):
            raise ErrorValidacion("Debe proporcionar una comida valida.")
        existente = self.obtener_comida_por_tipo(comida.tipo)
        if existente is not None:
            for elemento in comida.items:
                existente.agregar_item(elemento)
            return
        self._comidas.append(comida)

    def actualizar_comida(self, comida_actualizada: Comida) -> None:
        """Reemplaza una comida existente por su codigo identificador."""
        for indice, comida in enumerate(self._comidas):
            if comida.codigo == comida_actualizada.codigo:
                self._comidas[indice] = comida_actualizada
                return
        raise ErrorValidacion("No se encontro la comida a actualizar en el registro.")

    def eliminar_comida(self, codigo_comida: str) -> None:
        """Elimina una comida del registro diario."""
        cantidad_previa = len(self._comidas)
        self._comidas = list(
            filter(lambda comida: comida.codigo != codigo_comida, self._comidas)
        )
        if len(self._comidas) == cantidad_previa:
            raise ErrorValidacion("No se encontro la comida solicitada.")

    def limpiar_comidas_vacias(self) -> None:
        """Depura comidas que quedaron sin elementos."""
        self._comidas = list(filter(lambda comida: len(comida.items) > 0, self._comidas))

    def calcular_total_dia(self) -> ConsumoNutricional:
        """Calcula el consumo total del dia sumando todas las comidas."""
        totales = map(lambda comida: comida.calcular_total_comida(), self._comidas)
        return reduce(
            lambda acumulado, total: acumulado.sumar(total),
            totales,
            ConsumoNutricional.cero(),
        )
