from datetime import datetime


def parsear_fecha(valor):
    """Convierte el string 'YYYY-MM-DD' de un <input type='date'> a un objeto date.
    Devuelve None si el valor está vacío."""
    if not valor:
        return None
    if isinstance(valor, datetime):
        return valor
    return datetime.strptime(valor, "%Y-%m-%d").date()


def formatear_fecha(fecha, formato='corta'):
    """Formatea una fecha para mostrarla en la UI.
    Formatos disponibles:
    - 'corta': DD/MM/YYYY
    - 'input': YYYY-MM-DD (para usar en input type='date')
    - 'larga': dd de mm de yyyy
    """
    if not fecha:
        return ""
    if isinstance(fecha, datetime):
        fecha = fecha.date()
    if formato == 'input':
        return fecha.strftime("%Y-%m-%d")
    elif formato == 'larga':
        return fecha.strftime("%d de %m de %Y")
    else:  # 'corta'
        return fecha.strftime("%d/%m/%Y")
