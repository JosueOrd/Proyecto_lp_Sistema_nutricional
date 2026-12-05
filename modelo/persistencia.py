"""Interfaz e implementacion de persistencia con pickle y rutas absolutas."""

import pickle
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from modelo.alimento import Alimento
from modelo.excepciones import ErrorPersistencia
from modelo.persona import Persona
from modelo.rutas import (
    RUTA_ARCHIVO_ALIMENTOS,
    RUTA_ARCHIVO_CONFIGURACION,
    RUTA_ARCHIVO_PERSONAS,
    asegurar_directorios_sistema,
    resolver_ruta_datos,
)


class InterfazPersistencia(ABC):
    """Contrato abstracto para la persistencia de entidades y configuracion."""

    @abstractmethod
    def guardar_personas(self, personas: list[Persona]) -> None:
        """Almacena la lista de personas registradas."""

    @abstractmethod
    def cargar_personas(self) -> list[Persona] | None:
        """Carga las personas almacenadas o devuelve None si no existe archivo."""

    @abstractmethod
    def guardar_alimentos(self, alimentos: list[Alimento]) -> None:
        """Almacena el catalogo de alimentos."""

    @abstractmethod
    def cargar_alimentos(self) -> list[Alimento] | None:
        """Carga el catalogo de alimentos o devuelve None si no existe archivo."""

    @abstractmethod
    def guardar_configuracion(self, configuracion: dict[str, Any]) -> None:
        """Almacena la configuracion general del sistema."""

    @abstractmethod
    def cargar_configuracion(self) -> dict[str, Any] | None:
        """Carga la configuracion general o devuelve None si no existe archivo."""


class GestorPersistenciaArchivos(InterfazPersistencia):
    """Gestiona la serializacion y deserializacion en archivos binarios con pickle."""

    def __init__(
        self,
        ruta_personas: str | Path = RUTA_ARCHIVO_PERSONAS,
        ruta_alimentos: str | Path = RUTA_ARCHIVO_ALIMENTOS,
        ruta_configuracion: str | Path = RUTA_ARCHIVO_CONFIGURACION,
    ) -> None:
        asegurar_directorios_sistema()
        self._ruta_personas = resolver_ruta_datos(ruta_personas)
        self._ruta_alimentos = resolver_ruta_datos(ruta_alimentos)
        self._ruta_configuracion = resolver_ruta_datos(ruta_configuracion)

    @property
    def ruta_personas(self) -> Path:
        return self._ruta_personas

    @property
    def ruta_alimentos(self) -> Path:
        return self._ruta_alimentos

    @property
    def ruta_configuracion(self) -> Path:
        return self._ruta_configuracion

    def _escribir_pickle(self, ruta: Path, datos: Any, descripcion: str) -> None:
        """Serializa un objeto en disco garantizando que su directorio exista."""
        try:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with open(ruta, "wb") as archivo:
                pickle.dump(datos, archivo, protocol=pickle.HIGHEST_PROTOCOL)
        except (pickle.PickleError, OSError, TypeError) as error:
            raise ErrorPersistencia(
                f"No fue posible guardar {descripcion} en '{ruta.name}': {error}"
            ) from error

    def _leer_pickle(
        self,
        ruta: Path,
        tipo_esperado: type,
        descripcion: str,
    ) -> Any | None:
        """Deserializa un archivo validando existencia, contenido no vacio y tipo."""
        if not ruta.exists():
            return None

        try:
            if ruta.stat().st_size == 0:
                raise ErrorPersistencia(
                    f"El archivo de {descripcion} ('{ruta.name}') esta vacio."
                )
            with open(ruta, "rb") as archivo:
                datos = pickle.load(archivo)
        except ErrorPersistencia:
            raise
        except (
            EOFError,
            pickle.UnpicklingError,
            AttributeError,
            ImportError,
            ModuleNotFoundError,
            ValueError,
            OSError,
        ) as error:
            raise ErrorPersistencia(
                f"El archivo de {descripcion} ('{ruta.name}') esta corrupto o no se pudo leer: {error}"
            ) from error

        if not isinstance(datos, tipo_esperado):
            raise ErrorPersistencia(
                f"El archivo de {descripcion} ('{ruta.name}') contiene un formato invalido."
            )
        return datos

    def guardar_personas(self, personas: list[Persona]) -> None:
        self._escribir_pickle(self._ruta_personas, list(personas), "las personas")

    def cargar_personas(self) -> list[Persona] | None:
        return self._leer_pickle(self._ruta_personas, list, "personas")

    def guardar_alimentos(self, alimentos: list[Alimento]) -> None:
        self._escribir_pickle(self._ruta_alimentos, list(alimentos), "los alimentos")

    def cargar_alimentos(self) -> list[Alimento] | None:
        return self._leer_pickle(self._ruta_alimentos, list, "alimentos")

    def guardar_configuracion(self, configuracion: dict[str, Any]) -> None:
        self._escribir_pickle(
            self._ruta_configuracion,
            dict(configuracion),
            "la configuracion",
        )

    def cargar_configuracion(self) -> dict[str, Any] | None:
        return self._leer_pickle(self._ruta_configuracion, dict, "configuracion")
