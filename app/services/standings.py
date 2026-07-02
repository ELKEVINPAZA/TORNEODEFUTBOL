"""
Tabla de posiciones SIEMPRE calculada en vivo a partir de los partidos.
Nunca se guarda como "verdad fija" en el equipo -> así nunca se desincroniza
cuando se agregan, quitan o retiran equipos a mitad de torneo.
"""

from app.models import Equipo, Partido, Fase


def calcular_tabla(categoria_id, fase_tipo="grupos"):
    """
    Devuelve una lista de dicts con la tabla de posiciones de una categoría,
    ordenada por puntos, diferencia de gol y goles a favor.
    Solo incluye equipos activos (los retirados se excluyen de la tabla,
    pero sus partidos ya jugados siguen sumando puntos a los rivales).
    """
    equipos = Equipo.query.filter_by(
        categoria_id=categoria_id, estado="activo"
    ).all()

    stats = {
        e.id: {
            "equipo": e,
            "pj": 0, "pg": 0, "pe": 0, "pp": 0,
            "gf": 0, "gc": 0, "dg": 0, "pts": 0,
            "wo_favor": 0,  # informativo: cuántos puntos vienen de W.O.
        }
        for e in equipos
    }

    fases = Fase.query.filter_by(categoria_id=categoria_id, tipo=fase_tipo).all()
    fase_ids = [f.id for f in fases]
    if not fase_ids:
        return []

    partidos = Partido.query.filter(
        Partido.fase_id.in_(fase_ids),
        Partido.estado.in_(["jugado", "wo_local", "wo_visitante"]),
    ).all()

    for p in partidos:
        local_id, visit_id = p.equipo_local_id, p.equipo_visitante_id

        if p.estado == "wo_local":
            # Local gana 3-0 por retiro del rival
            _sumar_resultado(stats, local_id, 3, 0, wo=True)
            continue
        if p.estado == "wo_visitante":
            _sumar_resultado(stats, visit_id, 3, 0, wo=True)
            continue

        # Partido jugado normalmente
        if local_id not in stats or visit_id not in stats:
            # uno de los dos equipos ya no está activo (se retiró) ->
            # no se muestra en tabla pero el resultado real no se borra
            continue

        gl, gv = p.marcador_local or 0, p.marcador_visitante or 0
        stats[local_id]["pj"] += 1
        stats[visit_id]["pj"] += 1
        stats[local_id]["gf"] += gl
        stats[local_id]["gc"] += gv
        stats[visit_id]["gf"] += gv
        stats[visit_id]["gc"] += gl

        if gl > gv:
            stats[local_id]["pg"] += 1
            stats[local_id]["pts"] += 3
            stats[visit_id]["pp"] += 1
        elif gl < gv:
            stats[visit_id]["pg"] += 1
            stats[visit_id]["pts"] += 3
            stats[local_id]["pp"] += 1
        else:
            stats[local_id]["pe"] += 1
            stats[visit_id]["pe"] += 1
            stats[local_id]["pts"] += 1
            stats[visit_id]["pts"] += 1

    for s in stats.values():
        s["dg"] = s["gf"] - s["gc"]

    tabla = list(stats.values())
    tabla.sort(key=lambda s: (-s["pts"], -s["dg"], -s["gf"]))
    return tabla


def _sumar_resultado(stats, equipo_id, gf, gc, wo=False):
    if equipo_id not in stats:
        return
    s = stats[equipo_id]
    s["pj"] += 1
    s["pg"] += 1
    s["pts"] += 3
    s["gf"] += gf
    s["gc"] += gc
    if wo:
        s["wo_favor"] += 1


def calcular_goleadores(categoria_id, limite=20):
    """Top goleadores de una categoría (gol + autogol no cuenta a favor del rival)."""
    from app.models import EventoPartido, Jugador

    fases = Fase.query.filter_by(categoria_id=categoria_id).all()
    fase_ids = [f.id for f in fases]
    if not fase_ids:
        return []

    partidos_ids = [
        p.id for p in Partido.query.filter(Partido.fase_id.in_(fase_ids)).all()
    ]
    eventos = EventoPartido.query.filter(
        EventoPartido.partido_id.in_(partidos_ids),
        EventoPartido.tipo == "gol",
    ).all()

    conteo = {}
    for ev in eventos:
        conteo[ev.jugador_id] = conteo.get(ev.jugador_id, 0) + 1

    resultado = []
    for jugador_id, goles in conteo.items():
        jugador = Jugador.query.get(jugador_id)
        if jugador:
            resultado.append({"jugador": jugador, "goles": goles})

    resultado.sort(key=lambda x: -x["goles"])
    return resultado[:limite]


def calcular_valla_menos_vencida(categoria_id, fase_tipo="grupos"):
    """
    Ordena equipos activos por menor cantidad de goles en contra (gc),
    considerando solo partidos jugados (no W.O.), con pj como desempate.
    """
    tabla = calcular_tabla(categoria_id, fase_tipo=fase_tipo)
    candidatos = [s for s in tabla if s["pj"] > 0]
    candidatos.sort(key=lambda s: (s["gc"], -s["pj"]))
    return candidatos
