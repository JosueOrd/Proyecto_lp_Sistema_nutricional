"""Excepciones especificas del dominio y persistencia de NutriCore."""


class ErrorNutricore(Exception):
    """Excepcion base para errores controlados del sistema NutriCore."""


class ErrorValidacion(ErrorNutricore):
    """Error producido cuando los datos ingresados incumplen reglas de negocio."""


class ErrorAutenticacion(ErrorNutricore):
    """Error producido durante la validacion de credenciales de acceso."""


class ErrorPersistencia(ErrorNutricore):
    """Error producido al leer o guardar archivos serializados."""
