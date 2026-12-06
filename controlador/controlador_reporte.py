"""Controlador para la generacion y visualizacion de reportes nutricionales."""

from PyQt6.QtWidgets import QWidget

from modelo.enumeraciones import Nutriente
from modelo.excepciones import ErrorNutricore
from modelo.persona import Persona
from modelo.servicio_reportes import ServicioReportes
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import mostrar_advertencia, mostrar_error
from vista.vista_reportes import VistaReportes


class ControladorReporte:
    """Coordina la ejecucion de reportes entre ServicioReportes y VistaReportes."""

    def __init__(
        self,
        sistema: SistemaNutricional,
        servicio_reportes: ServicioReportes | None = None,
    ) -> None:
        self._sistema = sistema
        self._servicio = servicio_reportes or ServicioReportes()

    @property
    def servicio(self) -> ServicioReportes:
        return self._servicio

    def abrir_ventana_reportes(
        self,
        padre: QWidget | None = None,
        persona_objetivo: Persona | None = None,
    ) -> None:
        persona = (
            persona_objetivo
            if persona_objetivo is not None
            else self._sistema.usuario_activo
        )
        if persona is None:
            mostrar_advertencia(
                padre,
                "Sin sesión activa",
                "Debe seleccionar o autenticar una persona primero.",
            )
            return

        dialogo = VistaReportes(padre)
        dialogo.setWindowTitle(f"NutriCore - Reportes de {persona.nombre}")

        def generar() -> None:
            clave = dialogo.obtener_clave_reporte()
            try:
                if clave == "alimentos_calorias":
                    umbral = dialogo.interfaz.dspnUmbral.value()
                    tipo = dialogo.interfaz.cmbCriterio.currentText()
                    alimentos = self._servicio.reporte_alimentos_altos_en_calorias(
                        persona=persona,
                        minimo_calorias=umbral,
                        catalogo_alimentos=self._sistema.obtener_alimentos(),
                        tipo_filtro=tipo,
                    )
                    encabezados = [
                        "Código",
                        "Alimento",
                        "Tipo",
                        "Porción (g)",
                        "Calorías",
                        "Proteínas (g)",
                    ]
                    filas = [
                        [
                            alimento.codigo,
                            alimento.nombre,
                            alimento.tipo_etiqueta(),
                            f"{alimento.porcion_referencia_gramos:.1f}",
                            f"{alimento.aporte_base.calorias:.1f}",
                            f"{alimento.aporte_base.proteinas:.1f}",
                        ]
                        for alimento in alimentos
                    ]
                    resumen = (
                        f"Filtro aplicado: alimentos tipo '{tipo}' con al menos "
                        f"{umbral:.1f} kcal por porción.\n"
                        f"Total de alimentos encontrados: {len(alimentos)}."
                    )

                elif clave == "dias_incumplimiento":
                    min_prot = dialogo.interfaz.dspnUmbral.value()
                    dias = self._servicio.reporte_dias_incumplimiento_proteina(
                        persona=persona,
                        minimo_proteina=min_prot,
                        incluir_incumplimiento_objetivo=True,
                    )
                    encabezados = [
                        "Fecha",
                        "Calorías",
                        "Proteínas (g)",
                        "Carbohidratos (g)",
                        "Grasas (g)",
                        "Situación detectada",
                    ]
                    filas = []
                    for registro in dias:
                        total = registro.calcular_total_dia()
                        evaluacion = persona.evaluar_dia(registro.fecha)
                        detalle = (
                            "; ".join(evaluacion.observaciones)
                            if evaluacion.observaciones
                            else f"Proteína inferior a {min_prot:.1f} g"
                        )
                        filas.append(
                            [
                                registro.fecha.strftime("%d/%m/%Y"),
                                f"{total.calorias:.1f}",
                                f"{total.proteinas:.1f}",
                                f"{total.carbohidratos:.1f}",
                                f"{total.grasas:.1f}",
                                detalle,
                            ]
                        )
                    resumen = (
                        f"Usuario evaluado: {persona.nombre}.\n"
                        f"Días con proteína menor a {min_prot:.1f} g o incumplimiento de meta: "
                        f"{len(dias)}."
                    )

                elif clave == "consumo_momento":
                    agrupado = self._servicio.reporte_consumo_por_momento_comida(persona)
                    encabezados = [
                        "Momento de comida",
                        "Calorías (kcal)",
                        "Proteínas (g)",
                        "Carbohidratos (g)",
                        "Grasas (g)",
                    ]
                    filas = [
                        [
                            tipo.value,
                            f"{consumo.calorias:.1f}",
                            f"{consumo.proteinas:.1f}",
                            f"{consumo.carbohidratos:.1f}",
                            f"{consumo.grasas:.1f}",
                        ]
                        for tipo, consumo in agrupado.items()
                    ]
                    total_cal = sum(c.calorias for c in agrupado.values())
                    resumen = (
                        f"Distribución acumulada del historial de {persona.nombre} "
                        f"por momento de comida.\n"
                        f"Calorías totales acumuladas en todos los momentos: {total_cal:.1f} kcal."
                    )

                elif clave == "promedio_periodo":
                    f_ini, f_fin = dialogo.obtener_fechas()
                    promedio, acumulado, dias = (
                        self._servicio.reporte_promedio_calorico_periodo(
                            persona, f_ini, f_fin
                        )
                    )
                    encabezados = [
                        "Período evaluado",
                        "Días registrados",
                        "Promedio calórico diario",
                        "Calorías acumuladas",
                        "Proteínas acumuladas",
                        "Carbohidratos acumulados",
                        "Grasas acumuladas",
                    ]
                    rango_txt = f"{f_ini.strftime('%d/%m/%Y')} - {f_fin.strftime('%d/%m/%Y')}"
                    filas = [
                        [
                            rango_txt,
                            str(dias),
                            f"{promedio:.2f} kcal",
                            f"{acumulado.calorias:.1f} kcal",
                            f"{acumulado.proteinas:.1f} g",
                            f"{acumulado.carbohidratos:.1f} g",
                            f"{acumulado.grasas:.1f} g",
                        ]
                    ]
                    resumen = (
                        f"Cálculo acumulado y promedio diario para {persona.nombre} "
                        f"entre {rango_txt}.\n"
                        f"Promedio calórico diario: {promedio:.2f} kcal en {dias} día(s) con registros."
                    )

                elif clave == "comparativo_meta":
                    f_ini, f_fin = dialogo.obtener_fechas()
                    comparativo = self._servicio.reporte_comparativo_meta_vs_ingesta(
                        persona, f_ini, f_fin
                    )
                    encabezados = [
                        "Fecha",
                        "Meta (kcal)",
                        "Ingesta real (kcal)",
                        "Cumplimiento (%)",
                        "Estado",
                        "Observaciones",
                    ]
                    filas = [
                        [
                            fecha.strftime("%d/%m/%Y"),
                            f"{persona.objetivo.calorias_objetivo:.1f}",
                            f"{consumo.calorias:.1f}",
                            f"{evaluacion.obtener_porcentaje(Nutriente.CALORIAS):.1f}%",
                            "Cumplido" if evaluacion.cumplido else "Incumplido",
                            "; ".join(evaluacion.observaciones),
                        ]
                        for fecha, consumo, evaluacion in comparativo
                    ]
                    cumplidos = sum(1 for _, _, ev in comparativo if ev.cumplido)
                    resumen = (
                        f"Cruce meta ({persona.objetivo.nombre_objetivo()}) frente a "
                        f"ingesta real de {persona.nombre}.\n"
                        f"Días evaluados en el período: {len(comparativo)} | "
                        f"Días cumplidos: {cumplidos}."
                    )

                else:
                    nutriente = dialogo.interfaz.cmbCriterio.currentData()
                    if not isinstance(nutriente, Nutriente):
                        nutriente = Nutriente.CALORIAS
                    limite = dialogo.interfaz.spnLimite.value()
                    ranking = self._servicio.reporte_ranking_alimentos(
                        persona, nutriente, limite
                    )
                    encabezados = [
                        "Posición",
                        "Alimento",
                        "Tipo",
                        f"Aporte acumulado ({nutriente.value})",
                    ]
                    filas = [
                        [
                            str(posicion),
                            alimento.nombre,
                            alimento.tipo_etiqueta(),
                            f"{valor:.2f} {nutriente.unidad}",
                        ]
                        for posicion, (alimento, valor) in enumerate(ranking, start=1)
                    ]
                    resumen = (
                        f"Ranking de los {len(ranking)} alimentos con mayor aporte de "
                        f"{nutriente.value} en el historial de {persona.nombre}."
                    )

                dialogo.mostrar_resultados(encabezados, filas, resumen)
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al generar reporte", str(error))

        dialogo.interfaz.btnGenerar.clicked.connect(generar)
        dialogo.interfaz.cmbTipoReporte.currentIndexChanged.connect(lambda _: generar())
        dialogo.interfaz.btnCerrar.clicked.connect(dialogo.close)

        generar()
        dialogo.exec()
