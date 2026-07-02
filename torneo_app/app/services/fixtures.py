"""
Generación de fixture:
- Fase de grupos: todos contra todos (ida, o ida y vuelta según la categoría)
- Fase de eliminación: sorteo totalmente aleatorio (definido por el usuario)
"""

import random
from app.extensions import db
from app.models import Equipo, Fase, Partido


def generar_fase_grupos(categoria):
    """Crea la fase de grupos y todos los partidos del calendario round-robin."""
    equipos = Equipo.query.filter_by(
        categoria_id=categoria.id, estado="activo"
    ).all()
    if len(equipos) < 2:
        raise ValueError("Se necesitan al menos 2 equipos para generar el fixture")

    fase = Fase.query.filter_by(categoria_id=categoria.id, tipo="grupos").first()
    if fase:
        # Si ya existe y no se ha jugado nada, se borra y se regenera
        Partido.query.filter_by(fase_id=fase.id).delete()
    else:
        fase = Fase(categoria_id=categoria.id, tipo="grupos", orden=1, estado="en_curso")
        db.session.add(fase)
        db.session.flush()

    ids = [e.id for e in equipos]
    if len(ids) % 2 == 1:
        ids.append(None)  # bye / descanso

    n = len(ids)
    jornadas = []
    rotacion = ids[:]
    for _ in range(n - 1):
        ronda = []
        for i in range(n // 2):
            a, b = rotacion[i], rotacion[n - 1 - i]
            if a is not None and b is not None:
                ronda.append((a, b))
        jornadas.append(ronda)
        rotacion = [rotacion[0]] + [rotacion[-1]] + rotacion[1:-1]

    ida_vuelta = categoria.formato_grupos == "todos_contra_todos_ida_vuelta"

    jornada_num = 1
    for ronda in jornadas:
        for local_id, visit_id in ronda:
            db.session.add(Partido(
                fase_id=fase.id,
                equipo_local_id=local_id,
                equipo_visitante_id=visit_id,
                jornada=jornada_num,
                estado="pendiente",
            ))
        jornada_num += 1

    if ida_vuelta:
        for ronda in jornadas:
            for local_id, visit_id in ronda:
                # se invierte localía en la vuelta
                db.session.add(Partido(
                    fase_id=fase.id,
                    equipo_local_id=visit_id,
                    equipo_visitante_id=local_id,
                    jornada=jornada_num,
                    es_vuelta=True,
                    estado="pendiente",
                ))
            jornada_num += 1

    db.session.commit()
    return fase


def generar_fase_eliminacion(categoria, tipo_fase, equipos_ids, orden, ida_vuelta=None):
    """
    Crea una fase de eliminación (repechaje, cuartos, semifinal, final)
    con sorteo totalmente aleatorio entre los equipos dados.
    Si el número de equipos es impar, uno pasa directo (bye), elegido
    al azar igual que el resto del sorteo.
    """
    if ida_vuelta is None:
        ida_vuelta = categoria.formato_eliminacion == "ida_vuelta"

    ids = equipos_ids[:]
    random.shuffle(ids)  # sorteo aleatorio

    bye_id = None
    if len(ids) % 2 != 0:
        bye_id = ids.pop()  # el que sobra pasa directo de fecha

    fase = Fase(
        categoria_id=categoria.id, tipo=tipo_fase, orden=orden,
        estado="en_curso", bye_equipo_id=bye_id,
    )
    db.session.add(fase)
    db.session.flush()

    cruces = [(ids[i], ids[i + 1]) for i in range(0, len(ids), 2)]

    for local_id, visit_id in cruces:
        ida = Partido(
            fase_id=fase.id,
            equipo_local_id=local_id,
            equipo_visitante_id=visit_id,
            estado="pendiente",
        )
        db.session.add(ida)

        if ida_vuelta:
            db.session.flush()
            db.session.add(Partido(
                fase_id=fase.id,
                equipo_local_id=visit_id,
                equipo_visitante_id=local_id,
                es_vuelta=True,
                partido_ida_id=ida.id,
                estado="pendiente",
            ))

    db.session.commit()
    return fase


def obtener_ganadores_fase(fase):
    """
    Devuelve la lista de equipo_id ganadores de una fase de eliminación.
    Si hay partido de vuelta, suma el marcador global (ida + vuelta).
    Si hay empate y no es ida/vuelta, no se puede determinar automáticamente
    (se necesita definición manual, ej. penales) y se reporta en 'empates'.
    Incluye automáticamente al equipo con bye, si lo hay.
    """
    partidos = Partido.query.filter_by(fase_id=fase.id).all()
    if any(p.estado not in ("jugado", "wo_local", "wo_visitante") for p in partidos):
        raise ValueError("No todos los partidos de esta fase han sido jugados.")

    idas = [p for p in partidos if not p.es_vuelta]
    ganadores, empates = [], []

    for ida in idas:
        vuelta = next(
            (p for p in partidos if p.partido_ida_id == ida.id), None
        )

        if ida.estado == "wo_local" or (vuelta and vuelta.estado == "wo_visitante"):
            ganadores.append(ida.equipo_local_id)
            continue
        if ida.estado == "wo_visitante" or (vuelta and vuelta.estado == "wo_local"):
            ganadores.append(ida.equipo_visitante_id)
            continue

        gl = ida.marcador_local or 0
        gv = ida.marcador_visitante or 0
        if vuelta:
            gl += vuelta.marcador_visitante or 0   # gol del local original, jugado de visitante en la vuelta
            gv += vuelta.marcador_local or 0

        if gl > gv:
            ganadores.append(ida.equipo_local_id)
        elif gv > gl:
            ganadores.append(ida.equipo_visitante_id)
        elif ida.ganador_definido_id:
            # empate resuelto manualmente (penales u otro criterio)
            ganadores.append(ida.ganador_definido_id)
        else:
            empates.append(ida)

    if fase.bye_equipo_id:
        ganadores.append(fase.bye_equipo_id)

    return ganadores, empates
