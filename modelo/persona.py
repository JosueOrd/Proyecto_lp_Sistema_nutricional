"""Entidad Persona con datos de autenticacion, antropometria e historial."""

import hashlib
import re
from datetime import date

from modelo.consumo_nutricional import ConsumoNutricional
from modelo.enumeraciones import RolUsuario
from modelo.excepciones import ErrorValidacion
from modelo.objetivo_nutricional import EvaluacionObjetivo, Mantenimiento, ObjetivoNutricional
from modelo.registro_alimentacion import RegistroDiario

PATRON_NOMBRE_PERSONA = re.compile(
    r"^[A-Za-zAEIOUaeiouNnUu\u00C1\u00C9\u00CD\u00D3\u00DA\u00E1\u00E9\u00ED\u00F3\u00FA\u00D1\u00F1\u00DC\u00FC]+(?:\s+[A-Za-zAEIOUaeiouNnUu\u00C1\u00C9\u00CD\u00D3\u00DA\u00E1\u00E9\u00ED\u00F3\u00FA\u00D1\u00F1\u00DC\u00FC]+)*$"
)
SEXOS_PERMITIDOS = ("M", "F")


def validar_cedula(cedula: str) -> bool:
    """Valida una cedula ecuatoriana de 10 digitos con provincia y digito verificador."""
    if not isinstance(cedula, str):
        return False
    cedula_limpia = cedula.strip()
    if len(cedula_limpia) != 10 or not cedula_limpia.isdigit():
        return False
    if len(set(cedula_limpia)) <= 1:
        return False

    provincia = int(cedula_limpia[:2])
    if not (1 <= provincia <= 24 or provincia == 30):
        return False

    tercer_digito = int(cedula_limpia[2])
    if tercer_digito >= 6:
        return False

    suma = 0
    for indice, coeficiente in enumerate((2, 1, 2, 1, 2, 1, 2, 1, 2)):
        producto = int(cedula_limpia[indice]) * coeficiente
        if producto >= 10:
            producto -= 9
        suma += producto

    residuo = suma % 10
    digito_esperado = 0 if residuo == 0 else 10 - residuo
    return digito_esperado == int(cedula_limpia[9])


def cifrar_contrasena(contrasena: str) -> str:
    """Genera un resumen SHA-256 de la contrasena."""
    return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()


class Persona:
    """Usuario del sistema con perfil antropometrico, objetivo e historial."""

    def __init__(
        self,
        cedula: str,
        contrasena: str,
        nombre: str,
        edad: int,
        peso_kg: float,
        altura_cm: float,
        sexo: str,
        factor_actividad: float,
        objetivo: ObjetivoNutricional | None = None,
        contrasena_ya_cifrada: bool = False,
        rol: RolUsuario = RolUsuario.USUARIO,
        requiere_cambio_contrasena: bool = False,
    ) -> None:
        self._cedula = cedula.strip() if isinstance(cedula, str) else ""
        self._nombre = " ".join(nombre.strip().split()) if isinstance(nombre, str) else ""
        self._edad = int(edad)
        self._peso_kg = round(float(peso_kg), 2)
        self._altura_cm = round(float(altura_cm), 2)
        self._sexo = sexo.strip().upper() if isinstance(sexo, str) else ""
        self._factor_actividad = round(float(factor_actividad), 3)
        self._rol = rol if isinstance(rol, RolUsuario) else RolUsuario.USUARIO
        self._requiere_cambio_contrasena = (
            False
            if self._cedula == "admin" or self._rol == RolUsuario.ADMINISTRADOR
            else bool(requiere_cambio_contrasena)
        )
        self._historial_registros: list[RegistroDiario] = []

        if contrasena_ya_cifrada:
            self._contrasena_cifrada = contrasena
        else:
            self.definir_contrasena(contrasena)

        self.validar_datos()

        if objetivo is None:
            objetivo_inicial = Mantenimiento()
            self.asignar_objetivo(objetivo_inicial)
        else:
            self.asignar_objetivo(objetivo)

    @property
    def codigo(self) -> str:
        """Identificador unico de la persona basado en su cedula."""
        return self._cedula

    @property
    def cedula(self) -> str:
        return self._cedula

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def edad(self) -> int:
        return self._edad

    @property
    def peso_kg(self) -> float:
        return self._peso_kg

    @property
    def altura_cm(self) -> float:
        return self._altura_cm

    @property
    def sexo(self) -> str:
        return self._sexo

    @property
    def sexo_texto(self) -> str:
        return "Masculino" if self._sexo == "M" else "Femenino"

    @property
    def factor_actividad(self) -> float:
        return self._factor_actividad

    @property
    def objetivo(self) -> ObjetivoNutricional:
        return self._objetivo

    @property
    def rol(self) -> RolUsuario:
        return getattr(self, "_rol", RolUsuario.USUARIO)

    @property
    def es_administrador(self) -> bool:
        return self.rol == RolUsuario.ADMINISTRADOR

    @property
    def requiere_cambio_contrasena(self) -> bool:
        if self._cedula == "admin" or self.es_administrador:
            return False
        return getattr(self, "_requiere_cambio_contrasena", False)

    @property
    def historial_registros(self) -> list[RegistroDiario]:
        return sorted(self._historial_registros, key=lambda registro: registro.fecha)

    def definir_contrasena(self, contrasena_plana: str) -> None:
        """Valida y almacena la contrasena en formato cifrado."""
        if not isinstance(contrasena_plana, str) or len(contrasena_plana.strip()) < 4:
            raise ErrorValidacion(
                "La contraseña debe tener al menos 4 caracteres sin espacios vacíos."
            )
        self._contrasena_cifrada = cifrar_contrasena(contrasena_plana)

    def cambiar_contrasena_inicial(self, nueva_contrasena: str) -> None:
        """Establece una nueva contraseña personal tras el primer ingreso."""
        if self._cedula == "admin" or self.es_administrador:
            raise ErrorValidacion(
                "La cuenta de administrador mantiene siempre sus credenciales fijas."
            )
        if not isinstance(nueva_contrasena, str) or len(nueva_contrasena.strip()) < 4:
            raise ErrorValidacion(
                "La nueva contraseña debe tener al menos 4 caracteres."
            )
        if nueva_contrasena.strip() == self._cedula:
            raise ErrorValidacion(
                "La nueva contraseña debe ser diferente a su número de cédula."
            )
        self.definir_contrasena(nueva_contrasena)
        self._requiere_cambio_contrasena = False

    def verificar_contrasena(self, contrasena_plana: str) -> bool:
        """Comprueba si la contrasena ingresada coincide con la almacenada."""
        if not isinstance(contrasena_plana, str) or not contrasena_plana:
            return False
        return cifrar_contrasena(contrasena_plana) == self._contrasena_cifrada

    def validar_datos(self) -> None:
        """Valida las reglas antropometricas y de identificacion de la persona."""
        es_admin_principal = (
            self._cedula == "admin" and self._rol == RolUsuario.ADMINISTRADOR
        )
        if not es_admin_principal and not validar_cedula(self._cedula):
            raise ErrorValidacion(
                "La cédula ingresada no corresponde a una cédula ecuatoriana válida."
            )
        if not self._nombre or len(self._nombre) < 3:
            raise ErrorValidacion("El nombre debe tener al menos 3 caracteres.")
        if not PATRON_NOMBRE_PERSONA.match(self._nombre):
            raise ErrorValidacion("El nombre solo puede contener letras y espacios.")
        if not (10 <= self._edad <= 110):
            raise ErrorValidacion("La edad debe estar comprendida entre 10 y 110 años.")
        if not (25.0 <= self._peso_kg <= 350.0):
            raise ErrorValidacion("El peso debe estar entre 25.0 y 350.0 kg.")
        if not (100.0 <= self._altura_cm <= 250.0):
            raise ErrorValidacion("La altura debe estar entre 100.0 y 250.0 cm.")
        if self._sexo not in SEXOS_PERMITIDOS:
            raise ErrorValidacion("El sexo debe ser M (Masculino) o F (Femenino).")
        if not (1.1 <= self._factor_actividad <= 2.4):
            raise ErrorValidacion(
                "El factor de actividad debe estar entre 1.1 y 2.4."
            )

    def actualizar_perfil(
        self,
        nombre: str,
        edad: int,
        peso_kg: float,
        altura_cm: float,
        sexo: str,
        factor_actividad: float,
        nueva_contrasena: str | None = None,
        rol: RolUsuario | None = None,
        requiere_cambio_contrasena: bool | None = None,
    ) -> None:
        """Actualiza los datos personales y recalcula las metas del objetivo vigente."""
        respaldo = (
            self._nombre,
            self._edad,
            self._peso_kg,
            self._altura_cm,
            self._sexo,
            self._factor_actividad,
            self._contrasena_cifrada,
            getattr(self, "_rol", RolUsuario.USUARIO),
            getattr(self, "_requiere_cambio_contrasena", False),
        )
        try:
            self._nombre = " ".join(nombre.strip().split()) if isinstance(nombre, str) else ""
            self._edad = int(edad)
            self._peso_kg = round(float(peso_kg), 2)
            self._altura_cm = round(float(altura_cm), 2)
            self._sexo = sexo.strip().upper() if isinstance(sexo, str) else ""
            self._factor_actividad = round(float(factor_actividad), 3)

            if self._cedula != "admin":
                if nueva_contrasena is not None and nueva_contrasena != "":
                    self.definir_contrasena(nueva_contrasena)
                if isinstance(rol, RolUsuario):
                    self._rol = rol
                if requiere_cambio_contrasena is not None:
                    self._requiere_cambio_contrasena = bool(requiere_cambio_contrasena)

            self.validar_datos()
            self._objetivo.calcular_metas(self.calcular_gasto_energetico_total())
        except (ErrorValidacion, ValueError, TypeError, OverflowError):
            (
                self._nombre,
                self._edad,
                self._peso_kg,
                self._altura_cm,
                self._sexo,
                self._factor_actividad,
                self._contrasena_cifrada,
                self._rol,
                self._requiere_cambio_contrasena,
            ) = respaldo
            raise

    def calcular_tasa_metabolica_basal(self) -> float:
        """Calcula la TMB usando la ecuacion de Mifflin-St Jeor."""
        ajuste_sexo = 5.0 if self._sexo == "M" else -161.0
        tmb = (10.0 * self._peso_kg) + (6.25 * self._altura_cm) - (5.0 * self._edad) + ajuste_sexo
        return round(tmb, 2)

    def calcular_gasto_energetico_total(self) -> float:
        """Calcula el gasto energetico total diario (GET = TMB * factor)."""
        return round(self.calcular_tasa_metabolica_basal() * self._factor_actividad, 2)

    def asignar_objetivo(self, objetivo: ObjetivoNutricional) -> None:
        """Asigna un objetivo nutricional y calcula sus metas automaticamente."""
        if not isinstance(objetivo, ObjetivoNutricional):
            raise ErrorValidacion("Debe proporcionar un objetivo nutricional válido.")
        objetivo.calcular_metas(self.calcular_gasto_energetico_total())
        self._objetivo = objetivo

    def buscar_registro_por_fecha(self, fecha: date) -> RegistroDiario | None:
        """Devuelve el registro diario correspondiente a la fecha indicada."""
        coincidencias = list(
            filter(lambda registro: registro.fecha == fecha, self._historial_registros)
        )
        return coincidencias[0] if coincidencias else None

    def agregar_registro_diario(self, registro: RegistroDiario) -> None:
        """Agrega un nuevo registro diario validando que no exista otra entrada en la misma fecha."""
        if not isinstance(registro, RegistroDiario):
            raise ErrorValidacion("Debe proporcionar un registro diario válido.")
        if self.buscar_registro_por_fecha(registro.fecha) is not None:
            raise ErrorValidacion(
                f"Ya existe un registro para la fecha {registro.fecha.strftime('%d/%m/%Y')}."
            )
        self._historial_registros.append(registro)

    def actualizar_registro_diario(self, registro_actualizado: RegistroDiario) -> None:
        """Actualiza un registro diario existente por su codigo o fecha."""
        for indice, registro in enumerate(self._historial_registros):
            if (
                registro.codigo == registro_actualizado.codigo
                or registro.fecha == registro_actualizado.fecha
            ):
                self._historial_registros[indice] = registro_actualizado
                return
        raise ErrorValidacion("No se encontró el registro diario a actualizar.")

    def eliminar_registro_diario(self, codigo_registro: str) -> None:
        """Elimina un registro diario del historial por su codigo."""
        cantidad_previa = len(self._historial_registros)
        self._historial_registros = list(
            filter(
                lambda registro: registro.codigo != codigo_registro,
                self._historial_registros,
            )
        )
        if len(self._historial_registros) == cantidad_previa:
            raise ErrorValidacion("No se encontró el registro diario a eliminar.")

    def obtener_historial_registros(self) -> list[RegistroDiario]:
        """Devuelve el historial ordenado cronologicamente de mas reciente a mas antiguo."""
        return sorted(
            self._historial_registros,
            key=lambda registro: registro.fecha,
            reverse=True,
        )

    def evaluar_dia(self, fecha: date) -> EvaluacionObjetivo:
        """Evalua el cumplimiento del objetivo nutricional en la fecha indicada."""
        registro = self.buscar_registro_por_fecha(fecha)
        consumo = (
            registro.calcular_total_dia()
            if registro is not None
            else ConsumoNutricional.cero()
        )
        return self._objetivo.evaluar_cumplimiento(consumo)
