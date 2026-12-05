"""Gestion centralizada de rutas absolutas del proyecto NutriCore."""

from pathlib import Path

RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATOS = RUTA_BASE / "datos"
RUTA_IMAGENES = RUTA_BASE / "imagenes"
RUTA_VENTANAS = RUTA_BASE / "ventanas"
RUTA_DOCUMENTACION = RUTA_BASE / "documentacion"

RUTA_ARCHIVO_PERSONAS = RUTA_DATOS / "personas.pkl"
RUTA_ARCHIVO_ALIMENTOS = RUTA_DATOS / "alimentos.pkl"
RUTA_ARCHIVO_CONFIGURACION = RUTA_DATOS / "configuracion.pkl"

IMAGENES_SISTEMA = {
    "logo": "logo_nutricore.png",
    "registrar": "icono_registrar.png",
    "listar": "icono_listar.png",
    "mostrar": "icono_mostrar.png",
    "acerca_de": "icono_acerca_de.png",
}


def asegurar_directorios_sistema() -> None:
    """Crea las carpetas base requeridas si aun no existen."""
    for carpeta in (RUTA_DATOS, RUTA_IMAGENES):
        carpeta.mkdir(parents=True, exist_ok=True)


def resolver_ruta_datos(ruta_personalizada: str | Path) -> Path:
    """Convierte una ruta de archivo de datos en ruta absoluta dentro del proyecto."""
    ruta = Path(ruta_personalizada)
    if not ruta.is_absolute():
        ruta = RUTA_BASE / ruta
    return ruta.resolve()


def obtener_ruta_imagen(nombre_archivo: str) -> Path:
    """Devuelve la ruta absoluta de una imagen dentro de la carpeta de imagenes."""
    return (RUTA_IMAGENES / nombre_archivo).resolve()
