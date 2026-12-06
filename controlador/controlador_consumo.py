"""Controlador para el registro diario de comidas e historial nutricional."""

from datetime import date

from PyQt6.QtWidgets import QInputDialog, QWidget

from modelo.enumeraciones import TipoComida
from modelo.excepciones import ErrorNutricore
from modelo.persona import Persona
from modelo.registro_alimentacion import Comida, ItemConsumo, RegistroDiario
from modelo.sistema_nutricional import SistemaNutricional
from vista.utilidades_vista import (
    confirmar_accion,
    mostrar_advertencia,
    mostrar_error,
    mostrar_informacion,
)
from vista.vista_consumo import VistaConsumo


class ControladorConsumo:
    """Gestiona los registros diarios de alimentacion y su historial."""

    def __init__(self, sistema: SistemaNutricional) -> None:
        self._sistema = sistema

    def registrar_item_consumo(
        self,
        persona: Persona,
        fecha: date,
        tipo_comida: TipoComida,
        codigo_alimento: str,
        cantidad_gramos: float,
        peso_dia_kg: float,
    ) -> RegistroDiario:
        alimento = self._sistema.buscar_alimento_por_codigo(codigo_alimento)
        if alimento is None:
            raise ErrorNutricore("El alimento seleccionado no existe en el catálogo.")

        registro = persona.buscar_registro_por_fecha(fecha)
        if registro is None:
            codigo_reg = f"REG-{fecha.strftime('%Y%m%d')}"
            registro = RegistroDiario(codigo_reg, fecha, peso_dia_kg)
            persona.agregar_registro_diario(registro)
        else:
            registro.peso_registrado_kg = peso_dia_kg

        comida = registro.obtener_comida_por_tipo(tipo_comida)
        if comida is None:
            codigo_comida = f"COM-{fecha.strftime('%Y%m%d')}-{tipo_comida.name}"
            comida = Comida(codigo_comida, tipo_comida)
            registro.agregar_comida(comida)

        comida.agregar_item(ItemConsumo(alimento, cantidad_gramos))
        self._sistema.guardar_estado()
        return registro

    def actualizar_cantidad_item(
        self,
        persona: Persona,
        fecha: date,
        tipo_comida: TipoComida,
        codigo_alimento: str,
        nueva_cantidad: float,
    ) -> None:
        registro = persona.buscar_registro_por_fecha(fecha)
        if registro is None:
            raise ErrorNutricore("No existe un registro para la fecha seleccionada.")
        comida = registro.obtener_comida_por_tipo(tipo_comida)
        if comida is None:
            raise ErrorNutricore("No existe la comida seleccionada en el registro.")
        comida.actualizar_item(codigo_alimento, nueva_cantidad)
        self._sistema.guardar_estado()

    def quitar_item_consumo(
        self,
        persona: Persona,
        fecha: date,
        tipo_comida: TipoComida,
        codigo_alimento: str,
    ) -> None:
        registro = persona.buscar_registro_por_fecha(fecha)
        if registro is None:
            raise ErrorNutricore("No existe un registro para la fecha seleccionada.")
        comida = registro.obtener_comida_por_tipo(tipo_comida)
        if comida is None:
            raise ErrorNutricore("No existe la comida seleccionada en el registro.")
        comida.eliminar_item(codigo_alimento)
        registro.limpiar_comidas_vacias()
        self._sistema.guardar_estado()

    def eliminar_registro_dia(self, persona: Persona, fecha: date) -> None:
        registro = persona.buscar_registro_por_fecha(fecha)
        if registro is None:
            raise ErrorNutricore("No hay registro guardado para la fecha seleccionada.")
        persona.eliminar_registro_diario(registro.codigo)
        self._sistema.guardar_estado()

    def abrir_ventana_consumo(
        self,
        padre: QWidget | None = None,
        al_cambiar_estado=None,
    ) -> None:
        persona = self._sistema.usuario_activo
        if persona is None:
            mostrar_advertencia(
                padre,
                "Sin sesión activa",
                "Debe seleccionar o autenticar una persona primero.",
            )
            return

        dialogo = VistaConsumo(padre)
        dialogo.interfaz.lblPersonaNombre.setText(
            f"{persona.nombre} (Cédula: {persona.cedula})"
        )
        dialogo.cargar_catalogo_alimentos(self._sistema.obtener_alimentos())

        def refrescar_vista() -> None:
            fecha = dialogo.obtener_fecha_seleccionada()
            registro = persona.buscar_registro_por_fecha(fecha)
            dialogo.cargar_detalle_dia(registro, persona.peso_kg)

            historial = persona.obtener_historial_registros()
            evaluados = list(
                map(
                    lambda reg: (reg, persona.evaluar_dia(reg.fecha).cumplido),
                    historial,
                )
            )
            dialogo.cargar_historial(evaluados)

            total = (
                registro.calcular_total_dia()
                if registro is not None
                else None
            )
            objetivo = persona.objetivo
            cal_act = total.calorias if total is not None else 0.0
            prot_act = total.proteinas if total is not None else 0.0
            carb_act = total.carbohidratos if total is not None else 0.0
            grasas_act = total.grasas if total is not None else 0.0
            dialogo.interfaz.lblTotalesDia.setText(
                f"Totales del día: {cal_act:.1f} / {objetivo.calorias_objetivo:.1f} kcal | "
                f"Proteínas: {prot_act:.1f} / {objetivo.proteinas_objetivo:.1f} g | "
                f"Carbohidratos: {carb_act:.1f} / {objetivo.carbohidratos_objetivo:.1f} g | "
                f"Grasas: {grasas_act:.1f} / {objetivo.grasas_objetivo:.1f} g"
            )

            evaluacion = persona.evaluar_dia(fecha)
            estado = "Meta cumplida" if evaluacion.cumplido else "Meta pendiente"
            resumen_obs = [f"Evaluación ({estado}):"]
            for obs in evaluacion.observaciones:
                resumen_obs.append(f"  - {obs}")
            dialogo.interfaz.txaObservaciones.setPlainText("\n".join(resumen_obs))

        def agregar_item() -> None:
            codigo_alimento = dialogo.interfaz.cmbAlimento.currentData()
            if not codigo_alimento:
                mostrar_advertencia(
                    dialogo,
                    "Catálogo vacío",
                    "Debe registrar al menos un alimento en el catálogo.",
                )
                return
            tipo_comida = dialogo.interfaz.cmbTipoComida.currentData()
            fecha = dialogo.obtener_fecha_seleccionada()
            gramos = dialogo.interfaz.dspnCantidadGramos.value()
            peso_dia = dialogo.interfaz.dspnPesoDia.value()
            try:
                self.registrar_item_consumo(
                    persona=persona,
                    fecha=fecha,
                    tipo_comida=tipo_comida,
                    codigo_alimento=str(codigo_alimento),
                    cantidad_gramos=gramos,
                    peso_dia_kg=peso_dia,
                )
                refrescar_vista()
                if al_cambiar_estado:
                    al_cambiar_estado("Consumo diario registrado.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al registrar consumo", str(error))

        def guardar_peso() -> None:
            fecha = dialogo.obtener_fecha_seleccionada()
            peso_dia = dialogo.interfaz.dspnPesoDia.value()
            registro = persona.buscar_registro_por_fecha(fecha)
            try:
                if registro is None:
                    codigo_reg = f"REG-{fecha.strftime('%Y%m%d')}"
                    persona.agregar_registro_diario(
                        RegistroDiario(codigo_reg, fecha, peso_dia)
                    )
                else:
                    registro.peso_registrado_kg = peso_dia
                self._sistema.guardar_estado()
                refrescar_vista()
                mostrar_informacion(
                    dialogo,
                    "Peso guardado",
                    f"Peso registrado para el {fecha.strftime('%d/%m/%Y')}: {peso_dia:.2f} kg.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado("Peso diario actualizado.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al guardar peso", str(error))

        def modificar_cantidad() -> None:
            seleccion = dialogo.obtener_item_seleccionado()
            if seleccion is None:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Seleccione un alimento en la tabla de consumo para modificar sus gramos.",
                )
                return
            tipo_comida, codigo_alimento, gramos_actuales = seleccion
            nuevo_valor, aceptado = QInputDialog.getDouble(
                dialogo,
                "Modificar cantidad",
                "Nueva cantidad consumida (gramos):",
                gramos_actuales,
                1.0,
                5000.0,
                1,
            )
            if not aceptado:
                return
            try:
                self.actualizar_cantidad_item(
                    persona=persona,
                    fecha=dialogo.obtener_fecha_seleccionada(),
                    tipo_comida=tipo_comida,
                    codigo_alimento=codigo_alimento,
                    nueva_cantidad=nuevo_valor,
                )
                refrescar_vista()
                if al_cambiar_estado:
                    al_cambiar_estado("Cantidad de alimento actualizada.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al modificar", str(error))

        def quitar_item() -> None:
            seleccion = dialogo.obtener_item_seleccionado()
            if seleccion is None:
                mostrar_advertencia(
                    dialogo,
                    "Selección requerida",
                    "Seleccione un alimento de la tabla para quitarlo del registro.",
                )
                return
            tipo_comida, codigo_alimento, _ = seleccion
            if not confirmar_accion(
                dialogo,
                "Confirmar",
                "¿Desea quitar este alimento del consumo del día?",
            ):
                return
            try:
                self.quitar_item_consumo(
                    persona=persona,
                    fecha=dialogo.obtener_fecha_seleccionada(),
                    tipo_comida=tipo_comida,
                    codigo_alimento=codigo_alimento,
                )
                refrescar_vista()
                if al_cambiar_estado:
                    al_cambiar_estado("Alimento retirado del registro.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al quitar alimento", str(error))

        def eliminar_dia() -> None:
            fecha = dialogo.obtener_fecha_seleccionada()
            if not confirmar_accion(
                dialogo,
                "Eliminar registro completo",
                f"¿Desea eliminar todo el registro del día {fecha.strftime('%d/%m/%Y')}?",
            ):
                return
            try:
                self.eliminar_registro_dia(persona, fecha)
                refrescar_vista()
                mostrar_informacion(
                    dialogo,
                    "Registro eliminado",
                    "El registro diario fue eliminado del historial.",
                )
                if al_cambiar_estado:
                    al_cambiar_estado("Registro diario eliminado.")
            except ErrorNutricore as error:
                mostrar_error(dialogo, "Error al eliminar", str(error))

        def cargar_desde_historial() -> None:
            fecha_hist = dialogo.obtener_fecha_historial_seleccionada()
            if fecha_hist is not None:
                dialogo.establecer_fecha(fecha_hist)
                refrescar_vista()

        dialogo.interfaz.dtFecha.dateChanged.connect(lambda _: refrescar_vista())
        dialogo.interfaz.btnAgregarItem.clicked.connect(agregar_item)
        dialogo.interfaz.btnActualizarPeso.clicked.connect(guardar_peso)
        dialogo.interfaz.btnModificarCantidad.clicked.connect(modificar_cantidad)
        dialogo.interfaz.btnQuitarItem.clicked.connect(quitar_item)
        dialogo.interfaz.btnEliminarDia.clicked.connect(eliminar_dia)
        dialogo.interfaz.tblHistorialDias.itemSelectionChanged.connect(
            cargar_desde_historial
        )
        dialogo.interfaz.btnCerrar.clicked.connect(dialogo.close)

        refrescar_vista()
        dialogo.exec()
