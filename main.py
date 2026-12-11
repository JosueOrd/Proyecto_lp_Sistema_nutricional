"""Punto de entrada principal del sistema nutricional NutriCore."""

import sys
from pathlib import Path

RUTA_BASE = Path(__file__).resolve().parent
if str(RUTA_BASE) not in sys.path:
    sys.path.insert(0, str(RUTA_BASE))

from controlador.controlador_principal import ControladorPrincipal
from modelo.excepciones import ErrorNutricore


def iniciar_aplicacion() -> int:
    """Inicia la aplicacion de escritorio NutriCore."""
    try:
        controlador = ControladorPrincipal()
        return controlador.iniciar()
    except ErrorNutricore as error:
        print(f"Error critico al iniciar NutriCore: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(iniciar_aplicacion())
