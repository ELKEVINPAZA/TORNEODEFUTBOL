"""
Orquesta el avance entre fases de una categoría:
  grupos -> (clasificados directos + repechaje sorteado) -> semifinal -> final

No asume un único camino fijo: en cada paso solo combina "quiénes siguen"
(clasificados directos de grupos + ganadores de la fase anterior) y arma la
siguiente con sorteo aleatorio, así que sirve igual para Libre (con
repechaje) y para Recreativa (sin grupos, o con un camino más corto).
"""

from app.extensions import db
from app.models import Fase, Categoria
from app.services.standings import calcular_tabla
from app.services.fixtures import generar_fase_eliminacion, obtener_ganadores_fase

NOMBRES_BRACKET = {2: "final", 4: "semifinal", 8: "cuartos", 16: "octavos"}


def nombre_fase_por_cantidad(n):
    """Nombra la fase según el bracket estándar; si no calza, usa un nombre genérico."""
    return NOMBRES_BRACKET.get(n, f"ronda_de_{n}")


def grupos_completos(categoria_id):
    fase_grupos = Fase.query.filter_by(
        categoria_id=categoria_id, tipo="grupos"
    ).first()
    if not fase_grupos:
        return False
    pendientes = [p for p in fase_grupos.partidos if p.estado == "pendiente"]
    return len(pendientes) == 0


def fase_activa_lista_para_avanzar(categoria_id):
    """
    Devuelve la fase de eliminación 'en_curso' más reciente si todos sus
    partidos ya se jugaron (lista para sortear la siguiente ronda), o None
    si no hay ninguna o aún faltan partidos por jugar. Ignora 'grupos'
    (esa se cierra con cerrar_grupos_y_armar_repechaje, no con este flujo).
    """
    fase = (
        Fase.query.filter_by(categoria_id=categoria_id, estado="en_curso")
        .filter(Fase.tipo != "grupos")
        .order_by(Fase.orden.desc())
        .first()
    )
    if not fase:
        return None
    if any(p.estado == "pendiente" for p in fase.partidos):
        return None
    return fase


def cerrar_grupos_y_armar_repechaje(categoria_id):
    """
    Toma la tabla final de grupos, separa clasificados directos vs. el resto,
    cierra la fase de grupos y arma el repechaje sorteado con el resto.
    Si solo queda 1 equipo en el resto (o 0), no se crea repechaje: ese
    equipo (si existe) se considera clasificado directo también.
    """
    categoria = Categoria.query.get_or_404(categoria_id)
    if not grupos_completos(categoria_id):
        raise ValueError("Aún hay partidos de grupos sin jugar.")

    fase_grupos = Fase.query.filter_by(
        categoria_id=categoria_id, tipo="grupos"
    ).first()
    fase_grupos.estado = "finalizada"

    tabla = calcular_tabla(categoria_id, fase_tipo="grupos")
    n = categoria.clasificados_directos
    directos = tabla[:n]
    resto = tabla[n:]

    resultado = {
        "directos": [s["equipo"] for s in directos],
        "repechaje_creado": False,
        "fase_repechaje": None,
    }

    if len(resto) >= 2:
        resto_ids = [s["equipo"].id for s in resto]
        fase = generar_fase_eliminacion(
            categoria, tipo_fase="repechaje", equipos_ids=resto_ids, orden=2
        )
        resultado["repechaje_creado"] = True
        resultado["fase_repechaje"] = fase
    elif len(resto) == 1:
        # un único sobrante no tiene con quién cruzar -> pasa directo también
        resultado["directos"].append(resto[0]["equipo"])

    categoria.estado = "eliminacion"
    db.session.commit()
    return resultado


def avanzar_a_siguiente_fase(categoria_id, tipo_actual):
    """
    Toma los ganadores de `tipo_actual` (+ clasificados directos de grupos
    si esa fase fue justo la anterior) y arma automáticamente la siguiente
    ronda, nombrándola según el bracket estándar (4 equipos = semifinal,
    2 equipos = final, etc.) según cuántos equipos realmente queden -
    sin asumir un camino fijo, porque ese número puede no ser potencia de 2
    (ej. con bye de por medio).
    """
    categoria = Categoria.query.get_or_404(categoria_id)

    fase_actual = Fase.query.filter_by(
        categoria_id=categoria_id, tipo=tipo_actual
    ).first()
    if not fase_actual:
        raise ValueError(f"No existe una fase de tipo '{tipo_actual}' para combinar.")

    ganadores, empates = obtener_ganadores_fase(fase_actual)
    if empates:
        raise ValueError(
            f"Hay {len(empates)} cruce(s) empatado(s) en '{tipo_actual}' sin "
            "definición (ej. penales). Resuélvelos manualmente antes de avanzar."
        )

    fase_actual.estado = "finalizada"

    # Si el repechaje fue la fase anterior, hay que sumar los clasificados
    # directos de grupos (se vuelven a calcular desde la tabla ya cerrada)
    equipos_ids = list(ganadores)
    if tipo_actual == "repechaje":
        tabla = calcular_tabla(categoria_id, fase_tipo="grupos")
        n = categoria.clasificados_directos
        equipos_ids += [s["equipo"].id for s in tabla[:n]]

    if len(equipos_ids) < 2:
        raise ValueError("No hay suficientes equipos para crear la siguiente fase.")

    tipo_siguiente = nombre_fase_por_cantidad(len(equipos_ids))
    orden_siguiente = fase_actual.orden + 1

    nueva_fase = generar_fase_eliminacion(
        categoria, tipo_fase=tipo_siguiente,
        equipos_ids=equipos_ids, orden=orden_siguiente,
    )
    categoria.estado = tipo_siguiente
    db.session.commit()
    return nueva_fase
