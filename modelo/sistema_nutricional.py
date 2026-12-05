"""Fachada principal del modelo que gestiona personas, alimentos y persistencia."""

from datetime import date
from typing import Any

from modelo.alimento import Alimento, AlimentoNatural, AlimentoProcesado
from modelo.consumo_nutricional import ConsumoNutricional
from modelo.enumeraciones import NivelActividad, RolUsuario
from modelo.excepciones import (
    ErrorAutenticacion,
    ErrorPersistencia,
    ErrorValidacion,
)
from modelo.objetivo_nutricional import Mantenimiento
from modelo.persistencia import GestorPersistenciaArchivos, InterfazPersistencia
from modelo.persona import Persona


class SistemaNutricional:
    """Centraliza las operaciones CRUD, autenticacion y persistencia del sistema."""

    CEDULA_ADMIN = "admin"
    CONTRASENA_ADMIN = "admin"

    def __init__(
        self,
        persistencia: InterfazPersistencia | None = None,
    ) -> None:
        self._persistencia = persistencia or GestorPersistenciaArchivos()
        self._personas: list[Persona] = []
        self._alimentos: list[Alimento] = []
        self._configuracion: dict[str, Any] = {}
        self._usuario_activo: Persona | None = None
        self._advertencia_inicio: str | None = None

    @property
    def advertencia_inicio(self) -> str | None:
        return self._advertencia_inicio

    @property
    def usuario_activo(self) -> Persona | None:
        return self._usuario_activo

    @property
    def configuracion(self) -> dict[str, Any]:
        return dict(self._configuracion)

    def inicializar(self) -> None:
        """Carga el estado desde disco o crea datos iniciales de demostracion si faltan."""
        self._advertencia_inicio = None
        problemas: list[str] = []

        personas_cargadas: list[Persona] | None = None
        alimentos_cargados: list[Alimento] | None = None
        config_cargada: dict[str, Any] | None = None

        try:
            personas_cargadas = self._persistencia.cargar_personas()
        except ErrorPersistencia as error:
            problemas.append(str(error))

        try:
            alimentos_cargados = self._persistencia.cargar_alimentos()
        except ErrorPersistencia as error:
            problemas.append(str(error))

        try:
            config_cargada = self._persistencia.cargar_configuracion()
        except ErrorPersistencia as error:
            problemas.append(str(error))

        self._alimentos = (
            list(alimentos_cargados)
            if alimentos_cargados is not None
            else self._crear_catalogo_inicial()
        )
        self._personas = (
            list(personas_cargadas)
            if personas_cargadas is not None
            else [self._crear_administrador_inicial()]
        )
        self._configuracion = (
            dict(config_cargada)
            if config_cargada is not None
            else {
                "nombre_sistema": "NutriCore",
                "version": "1.0",
            }
        )

        cambio_migracion = False
        if not self._personas:
            self._personas = [self._crear_administrador_inicial()]
            cambio_migracion = True

        admin_existente = self.buscar_persona_por_cedula(self.CEDULA_ADMIN)
        if admin_existente is None:
            self._personas.insert(0, self._crear_administrador_inicial())
            cambio_migracion = True
        else:
            if not admin_existente.es_administrador:
                admin_existente._rol = RolUsuario.ADMINISTRADOR
                cambio_migracion = True
            if not admin_existente.verificar_contrasena(self.CONTRASENA_ADMIN):
                admin_existente.definir_contrasena(self.CONTRASENA_ADMIN)
                cambio_migracion = True

        if problemas:
            self._advertencia_inicio = (
                "Se detectaron inconvenientes al leer archivos previos y se restablecieron "
                "los datos seguros:\n- " + "\n- ".join(problemas)
            )

        if (
            personas_cargadas is None
            or alimentos_cargados is None
            or config_cargada is None
            or cambio_migracion
            or problemas
        ):
            self.guardar_estado()

    def guardar_estado(self) -> None:
        """Persiste personas, catalogo de alimentos y configuracion en disco."""
        self._persistencia.guardar_personas(self._personas)
        self._persistencia.guardar_alimentos(self._alimentos)
        self._persistencia.guardar_configuracion(self._configuracion)

    def autenticar(self, cedula: str, contrasena: str) -> Persona:
        """Valida credenciales de acceso y establece el usuario activo."""
        cedula_limpia = cedula.strip() if isinstance(cedula, str) else ""
        if not cedula_limpia:
            raise ErrorAutenticacion("Debe ingresar su usuario o cedula.")
        if not contrasena:
            raise ErrorAutenticacion("Debe ingresar su contraseña.")

        persona = self.buscar_persona_por_cedula(cedula_limpia)
        if persona is None or not persona.verificar_contrasena(contrasena):
            raise ErrorAutenticacion("Usuario/cedula o contraseña incorrectos.")

        self._usuario_activo = persona
        return persona

    def cambiar_contrasena_primer_ingreso(
        self,
        persona: Persona,
        nueva_contrasena: str,
    ) -> None:
        """Actualiza la contraseña inicial del usuario y persiste el cambio."""
        persona.cambiar_contrasena_inicial(nueva_contrasena)
        self.guardar_estado()

    def seleccionar_usuario_activo(self, cedula: str) -> Persona:
        """Cambia la persona en seguimiento dentro de la sesion actual."""
        persona = self.buscar_persona_por_cedula(cedula)
        if persona is None:
            raise ErrorValidacion(f"No existe una persona registrada con cedula {cedula}.")
        self._usuario_activo = persona
        return persona

    def cerrar_sesion(self) -> None:
        """Cierra la sesion del usuario activo."""
        self._usuario_activo = None

    def agregar_persona(self, persona: Persona) -> None:
        if not isinstance(persona, Persona):
            raise ErrorValidacion("El objeto proporcionado no es una Persona valida.")
        if self.buscar_persona_por_cedula(persona.cedula) is not None:
            raise ErrorValidacion(
                f"Ya existe una persona registrada con la cedula {persona.cedula}."
            )
        self._personas.append(persona)
        self.guardar_estado()

    def actualizar_persona(self, persona_actualizada: Persona) -> None:
        if not isinstance(persona_actualizada, Persona):
            raise ErrorValidacion("El objeto proporcionado no es una Persona valida.")
        for indice, persona in enumerate(self._personas):
            if persona.cedula == persona_actualizada.cedula:
                self._personas[indice] = persona_actualizada
                if (
                    self._usuario_activo is not None
                    and self._usuario_activo.cedula == persona_actualizada.cedula
                ):
                    self._usuario_activo = persona_actualizada
                self.guardar_estado()
                return
        raise ErrorValidacion(
            f"No se encontro una persona con la cedula {persona_actualizada.cedula}."
        )

    def eliminar_persona(self, cedula: str) -> None:
        cedula_limpia = cedula.strip() if isinstance(cedula, str) else ""
        if cedula_limpia == self.CEDULA_ADMIN:
            raise ErrorValidacion(
                "La cuenta principal de administrador no puede eliminarse."
            )
        if self._usuario_activo is not None and self._usuario_activo.cedula == cedula_limpia:
            raise ErrorValidacion(
                "No puede eliminar el usuario que tiene la sesion activa."
            )
        cantidad_previa = len(self._personas)
        self._personas = list(
            filter(lambda persona: persona.cedula != cedula_limpia, self._personas)
        )
        if len(self._personas) == cantidad_previa:
            raise ErrorValidacion(
                f"No existe una persona registrada con la cedula {cedula_limpia}."
            )
        self.guardar_estado()

    def buscar_persona_por_cedula(self, cedula: str) -> Persona | None:
        cedula_limpia = cedula.strip() if isinstance(cedula, str) else ""
        coincidencias = list(
            filter(lambda persona: persona.cedula == cedula_limpia, self._personas)
        )
        return coincidencias[0] if coincidencias else None

    def obtener_personas(self) -> list[Persona]:
        return sorted(self._personas, key=lambda persona: persona.nombre.lower())

    def agregar_alimento(self, alimento: Alimento) -> None:
        if not isinstance(alimento, Alimento):
            raise ErrorValidacion("El objeto proporcionado no es un Alimento valido.")
        if self.buscar_alimento_por_codigo(alimento.codigo) is not None:
            raise ErrorValidacion(
                f"Ya existe un alimento registrado con el codigo {alimento.codigo}."
            )
        self._alimentos.append(alimento)
        self.guardar_estado()

    def actualizar_alimento(self, alimento_actualizado: Alimento) -> None:
        if not isinstance(alimento_actualizado, Alimento):
            raise ErrorValidacion("El objeto proporcionado no es un Alimento valido.")
        for indice, alimento in enumerate(self._alimentos):
            if alimento.codigo == alimento_actualizado.codigo:
                self._alimentos[indice] = alimento_actualizado
                self.guardar_estado()
                return
        raise ErrorValidacion(
            f"No existe un alimento registrado con el codigo {alimento_actualizado.codigo}."
        )

    def eliminar_alimento(self, codigo: str) -> None:
        codigo_limpio = codigo.strip().upper() if isinstance(codigo, str) else ""
        cantidad_previa = len(self._alimentos)
        self._alimentos = list(
            filter(lambda alimento: alimento.codigo != codigo_limpio, self._alimentos)
        )
        if len(self._alimentos) == cantidad_previa:
            raise ErrorValidacion(
                f"No existe un alimento registrado con el codigo {codigo_limpio}."
            )
        self.guardar_estado()

    def buscar_alimento_por_codigo(self, codigo: str) -> Alimento | None:
        codigo_limpio = codigo.strip().upper() if isinstance(codigo, str) else ""
        coincidencias = list(
            filter(lambda alimento: alimento.codigo == codigo_limpio, self._alimentos)
        )
        return coincidencias[0] if coincidencias else None

    def obtener_alimentos(self) -> list[Alimento]:
        return sorted(self._alimentos, key=lambda alimento: alimento.nombre.lower())

    def generar_codigo_alimento(self) -> str:
        """Genera un codigo correlativo disponible para un nuevo alimento."""
        numero = len(self._alimentos) + 1
        while self.buscar_alimento_por_codigo(f"ALI-{numero:03d}") is not None:
            numero += 1
        return f"ALI-{numero:03d}"

    def _crear_catalogo_inicial(self) -> list[Alimento]:
        """Construye un catalogo base de alimentos naturales y procesados."""
        return [
            AlimentoNatural(
                codigo="ALI-001",
                nombre="Avena en hojuelas",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(389.0, 16.9, 66.3, 6.9),
                grupo_alimento="Cereales",
                origen="Vegetal",
            ),
            AlimentoNatural(
                codigo="ALI-002",
                nombre="Huevo entero",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(143.0, 12.6, 0.7, 9.5),
                grupo_alimento="Proteinas",
                origen="Animal",
            ),
            AlimentoNatural(
                codigo="ALI-003",
                nombre="Pechuga de pollo",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(165.0, 31.0, 0.0, 3.6),
                grupo_alimento="Carnes magras",
                origen="Animal",
            ),
            AlimentoNatural(
                codigo="ALI-004",
                nombre="Arroz integral cocido",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(123.0, 2.7, 25.6, 1.0),
                grupo_alimento="Cereales",
                origen="Vegetal",
            ),
            AlimentoNatural(
                codigo="ALI-005",
                nombre="Aguacate",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(160.0, 2.0, 8.5, 14.7),
                grupo_alimento="Frutas y grasas saludables",
                origen="Vegetal",
            ),
            AlimentoNatural(
                codigo="ALI-006",
                nombre="Manzana roja",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(52.0, 0.3, 13.8, 0.2),
                grupo_alimento="Frutas",
                origen="Vegetal",
            ),
            AlimentoProcesado(
                codigo="ALI-007",
                nombre="Yogur griego natural",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(97.0, 9.0, 3.9, 5.0),
                marca="NutriLactea",
                sodio_mg=45.0,
                azucares_anadidos_gramos=0.0,
                sellos_advertencia=[],
            ),
            AlimentoProcesado(
                codigo="ALI-008",
                nombre="Pan integral de molde",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(252.0, 9.5, 43.0, 4.2),
                marca="GranoAndino",
                sodio_mg=410.0,
                azucares_anadidos_gramos=3.8,
                sellos_advertencia=["Alto en sodio"],
            ),
            AlimentoProcesado(
                codigo="ALI-009",
                nombre="Barra de cereal y chocolate",
                porcion_referencia_gramos=100.0,
                aporte_base=ConsumoNutricional(435.0, 8.0, 62.0, 17.5),
                marca="EnergiaPlus",
                sodio_mg=195.0,
                azucares_anadidos_gramos=24.0,
                sellos_advertencia=["Alto en azucares", "Alto en calorias"],
            ),
        ]

    def _crear_administrador_inicial(self) -> Persona:
        """Crea la cuenta fija de administrador del sistema."""
        return Persona(
            cedula=self.CEDULA_ADMIN,
            contrasena=self.CONTRASENA_ADMIN,
            nombre="Administrador NutriCore",
            edad=30,
            peso_kg=70.0,
            altura_cm=172.0,
            sexo="M",
            factor_actividad=NivelActividad.MODERADO.factor,
            objetivo=Mantenimiento(),
            rol=RolUsuario.ADMINISTRADOR,
            requiere_cambio_contrasena=False,
        )
