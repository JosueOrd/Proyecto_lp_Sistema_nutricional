"""Servicio funcional de generacion de reportes nutricionales."""

from datetime import date
from functools import reduce

from modelo.alimento import Alimento
from modelo.consumo_nutricional import ConsumoNutricional
from modelo.enumeraciones import Nutriente, RolUsuario, TipoComida
from modelo.excepciones import ErrorValidacion
from modelo.objetivo_nutricional import (
    EvaluacionObjetivo,
    GananciaMasa,
    Mantenimiento,
    PerdidaPeso,
)
from modelo.persona import Persona
from modelo.registro_alimentacion import Comida, ItemConsumo, RegistroDiario


class ServicioReportes:
    """Calcula reportes nutricionales aplicando programacion funcional (map, filter, reduce)."""

    def _extraer_alimentos_consumidos(self, persona: Persona) -> list[Alimento]:
        """Obtiene la lista sin duplicados de alimentos consumidos por la persona."""
        registros = persona.historial_registros
        comidas = reduce(
            lambda acumulado, registro: acumulado + registro.comidas,
            registros,
            [],
        )
        elementos = reduce(
            lambda acumulado, comida: acumulado + comida.items,
            comidas,
            [],
        )
        alimentos_unicos: dict[str, Alimento] = {}
        for alimento in map(lambda item: item.alimento, elementos):
            alimentos_unicos[alimento.codigo] = alimento
        return list(alimentos_unicos.values())

    def reporte_alimentos_altos_en_calorias(
        self,
        persona: Persona,
        minimo_calorias: float,
        catalogo_alimentos: list[Alimento] | None = None,
        tipo_filtro: str = "Todos",
    ) -> list[Alimento]:
        """Reporte 1 (Filtro): alimentos con calorias base mayores o iguales al umbral."""
        if minimo_calorias < 0:
            raise ErrorValidacion("El umbral minimo de calorias no puede ser negativo.")

        fuente = (
            list(catalogo_alimentos)
            if catalogo_alimentos is not None
            else self._extraer_alimentos_consumidos(persona)
        )
        filtrados_calorias = filter(
            lambda alimento: alimento.aporte_base.calorias >= minimo_calorias,
            fuente,
        )
        if tipo_filtro in ("Natural", "Procesado"):
            filtrados = filter(
                lambda alimento: alimento.tipo_etiqueta() == tipo_filtro,
                filtrados_calorias,
            )
        else:
            filtrados = filtrados_calorias

        return sorted(
            filtrados,
            key=lambda alimento: alimento.aporte_base.calorias,
            reverse=True,
        )

    def reporte_dias_incumplimiento_proteina(
        self,
        persona: Persona,
        minimo_proteina: float,
        incluir_incumplimiento_objetivo: bool = True,
    ) -> list[RegistroDiario]:
        """Reporte 2 (Filtro): dias con baja ingesta proteica o incumplimiento de meta."""
        if minimo_proteina < 0:
            raise ErrorValidacion("La proteina minima no puede ser negativa.")

        def cumple_criterio_incumplimiento(registro: RegistroDiario) -> bool:
            total = registro.calcular_total_dia()
            falta_proteina = total.proteinas < minimo_proteina
            if not incluir_incumplimiento_objetivo:
                return falta_proteina
            evaluacion = persona.evaluar_dia(registro.fecha)
            return falta_proteina or (not evaluacion.cumplido)

        dias_filtrados = list(
            filter(cumple_criterio_incumplimiento, persona.historial_registros)
        )
        return sorted(dias_filtrados, key=lambda registro: registro.fecha, reverse=True)

    def reporte_consumo_por_momento_comida(
        self,
        persona: Persona,
    ) -> dict[TipoComida, ConsumoNutricional]:
        """Reporte 3 (Agrupacion): total nutricional acumulado por momento de comida."""
        todas_comidas: list[Comida] = reduce(
            lambda acumulado, registro: acumulado + registro.comidas,
            persona.historial_registros,
            [],
        )

        resultado: dict[TipoComida, ConsumoNutricional] = {}
        for tipo in TipoComida:
            comidas_tipo = list(filter(lambda comida: comida.tipo == tipo, todas_comidas))
            consumos_tipo = map(
                lambda comida: comida.calcular_total_comida(),
                comidas_tipo,
            )
            total_tipo = reduce(
                lambda acumulado, aporte: acumulado.sumar(aporte),
                consumos_tipo,
                ConsumoNutricional.cero(),
            )
            resultado[tipo] = total_tipo
        return resultado

    def reporte_promedio_calorico_periodo(
        self,
        persona: Persona,
        fecha_inicio: date,
        fecha_fin: date,
    ) -> tuple[float, ConsumoNutricional, int]:
        """Reporte 4 (Calculo acumulado y promedio): promedio calorico y acumulado del periodo."""
        if fecha_inicio > fecha_fin:
            raise ErrorValidacion(
                "La fecha inicial no puede ser posterior a la fecha final."
            )

        registros_rango = list(
            filter(
                lambda registro: fecha_inicio <= registro.fecha <= fecha_fin,
                persona.historial_registros,
            )
        )
        if not registros_rango:
            return 0.0, ConsumoNutricional.cero(), 0

        consumos_diarios = list(
            map(lambda registro: registro.calcular_total_dia(), registros_rango)
        )
        acumulado = reduce(
            lambda total, diario: total.sumar(diario),
            consumos_diarios,
            ConsumoNutricional.cero(),
        )
        cantidad_dias = len(registros_rango)
        promedio_calorias = round(acumulado.calorias / cantidad_dias, 2)
        return promedio_calorias, acumulado, cantidad_dias

    def reporte_comparativo_meta_vs_ingesta(
        self,
        persona: Persona,
        fecha_inicio: date,
        fecha_fin: date,
    ) -> list[tuple[date, ConsumoNutricional, EvaluacionObjetivo]]:
        """Reporte 5 (Cruce de informacion): meta nutricional vs ingesta real por fecha."""
        if fecha_inicio > fecha_fin:
            raise ErrorValidacion(
                "La fecha inicial no puede ser posterior a la fecha final."
            )

        registros_rango = sorted(
            filter(
                lambda registro: fecha_inicio <= registro.fecha <= fecha_fin,
                persona.historial_registros,
            ),
            key=lambda registro: registro.fecha,
        )

        return list(
            map(
                lambda registro: (
                    registro.fecha,
                    registro.calcular_total_dia(),
                    persona.evaluar_dia(registro.fecha),
                ),
                registros_rango,
            )
        )

    def reporte_ranking_alimentos(
        self,
        persona: Persona,
        nutriente: Nutriente,
        cantidad_maxima: int = 5,
    ) -> list[tuple[Alimento, float]]:
        """Reporte 6 (Cruce de informacion): ranking de alimentos segun aporte por nutriente."""
        if cantidad_maxima <= 0:
            raise ErrorValidacion("La cantidad maxima del ranking debe ser mayor que cero.")

        comidas = reduce(
            lambda acumulado, registro: acumulado + registro.comidas,
            persona.historial_registros,
            [],
        )
        elementos: list[ItemConsumo] = reduce(
            lambda acumulado, comida: acumulado + comida.items,
            comidas,
            [],
        )
        if not elementos:
            return []

        def acumular_aporte(
            tabla: dict[str, tuple[Alimento, float]],
            elemento: ItemConsumo,
        ) -> dict[str, tuple[Alimento, float]]:
            aporte = elemento.calcular_aporte_nutricional().obtener_valor(nutriente)
            codigo = elemento.alimento.codigo
            if codigo in tabla:
                alimento_guardado, valor_actual = tabla[codigo]
                tabla[codigo] = (alimento_guardado, round(valor_actual + aporte, 2))
            else:
                tabla[codigo] = (elemento.alimento, round(aporte, 2))
            return tabla

        acumulado_por_alimento = reduce(acumular_aporte, elementos, {})
        ordenados = sorted(
            acumulado_por_alimento.values(),
            key=lambda par: par[1],
            reverse=True,
        )
        return ordenados[:cantidad_maxima]

    def reporte_general_sistema(
        self,
        personas: list[Persona],
        catalogo_alimentos: list[Alimento],
    ) -> dict:
        """Reporte administrativo general sobre usuarios, alimentos y consumo global."""
        usuarios_regulares = list(
            filter(lambda persona: persona.rol == RolUsuario.USUARIO, personas)
        )
        administradores = list(
            filter(lambda persona: persona.rol == RolUsuario.ADMINISTRADOR, personas)
        )

        hombres = len(list(filter(lambda p: p.sexo == "M", usuarios_regulares)))
        mujeres = len(list(filter(lambda p: p.sexo == "F", usuarios_regulares)))

        perdida = len(
            list(filter(lambda p: isinstance(p.objetivo, PerdidaPeso), usuarios_regulares))
        )
        ganancia = len(
            list(filter(lambda p: isinstance(p.objetivo, GananciaMasa), usuarios_regulares))
        )
        mantenimiento = len(
            list(filter(lambda p: isinstance(p.objetivo, Mantenimiento), usuarios_regulares))
        )

        suma_edades = reduce(
            lambda acumulado, p: acumulado + p.edad,
            usuarios_regulares,
            0,
        )
        edad_promedio = (
            round(suma_edades / len(usuarios_regulares), 1)
            if usuarios_regulares
            else 0.0
        )

        alimentos_naturales = len(
            list(filter(lambda a: a.tipo_etiqueta() == "Natural", catalogo_alimentos))
        )
        alimentos_procesados = len(
            list(filter(lambda a: a.tipo_etiqueta() == "Procesado", catalogo_alimentos))
        )

        todos_registros = reduce(
            lambda acumulado, p: acumulado + p.historial_registros,
            usuarios_regulares,
            [],
        )
        calorias_totales = reduce(
            lambda acumulado, reg: acumulado + reg.calcular_total_dia().calorias,
            todos_registros,
            0.0,
        )
        promedio_calorico_global = (
            round(calorias_totales / len(todos_registros), 2)
            if todos_registros
            else 0.0
        )

        def resumir_usuario(persona: Persona) -> dict:
            registros = persona.obtener_historial_registros()
            total_dias = len(registros)
            suma_cal = reduce(
                lambda acum, reg: acum + reg.calcular_total_dia().calorias,
                registros,
                0.0,
            )
            promedio_cal = round(suma_cal / total_dias, 1) if total_dias > 0 else 0.0
            ultimo_peso = (
                registros[0].peso_registrado_kg if total_dias > 0 else persona.peso_kg
            )
            cumplidos = len(
                list(
                    filter(
                        lambda reg: persona.evaluar_dia(reg.fecha).cumplido,
                        registros,
                    )
                )
            )
            return {
                "cedula": persona.cedula,
                "nombre": persona.nombre,
                "sexo": persona.sexo_texto,
                "edad": persona.edad,
                "objetivo": persona.objetivo.nombre_objetivo(),
                "dias_registrados": total_dias,
                "dias_cumplidos": cumplidos,
                "promedio_calorias": promedio_cal,
                "ultimo_peso": ultimo_peso,
            }

        detalle_usuarios = list(map(resumir_usuario, usuarios_regulares))

        return {
            "total_cuentas": len(personas),
            "total_usuarios": len(usuarios_regulares),
            "total_administradores": len(administradores),
            "usuarios_masculino": hombres,
            "usuarios_femenino": mujeres,
            "edad_promedio": edad_promedio,
            "objetivo_perdida": perdida,
            "objetivo_ganancia": ganancia,
            "objetivo_mantenimiento": mantenimiento,
            "total_alimentos": len(catalogo_alimentos),
            "alimentos_naturales": alimentos_naturales,
            "alimentos_procesados": alimentos_procesados,
            "total_registros_diarios": len(todos_registros),
            "promedio_calorico_global": promedio_calorico_global,
            "detalle_usuarios": detalle_usuarios,
        }
