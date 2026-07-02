"""
Maneja altas y bajas de equipos a mitad de torneo sin romper el sistema.

Regla de retiro (definida por el usuario):
- Todos los partidos PENDIENTES de un equipo retirado (haya jugado contra
  ese rival o no) se marcan como W.O. a favor del rival -> 3 puntos, 0 goles.
- Los partidos YA JUGADOS contra el equipo retirado mantienen su resultado real.
- El equipo retirado se oculta de la tabla pero su historial no se borra.
"""

from datetime import date
from app.extensions import db
from app.models import Equipo, Partido, Fase


def retirar_equipo(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)
    if equipo.estado == "retirado":
        return equipo, []

    equipo.estado = "retirado"
    equipo.fecha_retiro = date.today()

    fases_categoria = Fase.query.filter_by(categoria_id=equipo.categoria_id).all()
    fase_ids = [f.id for f in fases_categoria]

    pendientes = Partido.query.filter(
        Partido.fase_id.in_(fase_ids),
        Partido.estado == "pendiente",
        db.or_(
            Partido.equipo_local_id == equipo_id,
            Partido.equipo_visitante_id == equipo_id,
        ),
    ).all()

    afectados = []
    for p in pendientes:
        if p.equipo_local_id == equipo_id:
            p.estado = "wo_visitante"
        else:
            p.estado = "wo_local"
        p.es_wo_por_retiro = True
        p.marcador_local = None
        p.marcador_visitante = None
        afectados.append(p)

    db.session.commit()
    return equipo, afectados


def reactivar_equipo(equipo_id):
    """
    Por si te equivocas o el equipo vuelve. Revierte los W.O. generados
    por retiro (no toca partidos que ya tenían resultado real antes del retiro).
    """
    equipo = Equipo.query.get_or_404(equipo_id)
    equipo.estado = "activo"
    equipo.fecha_retiro = None

    afectados = Partido.query.filter(
        db.or_(
            Partido.equipo_local_id == equipo_id,
            Partido.equipo_visitante_id == equipo_id,
        ),
        Partido.es_wo_por_retiro.is_(True),
    ).all()

    for p in afectados:
        p.estado = "pendiente"
        p.es_wo_por_retiro = False

    db.session.commit()
    return equipo, afectados


def puede_agregar_equipo_a_fixture(categoria_id):
    """
    True si la fase de grupos aún no ha iniciado (ningún partido jugado),
    en cuyo caso se puede regenerar el fixture automáticamente.
    Si ya hay partidos jugados, el sistema avisa para encaje manual.
    """
    fase_grupos = Fase.query.filter_by(
        categoria_id=categoria_id, tipo="grupos"
    ).first()
    if not fase_grupos:
        return True

    jugados = Partido.query.filter_by(
        fase_id=fase_grupos.id, estado="jugado"
    ).count()
    return jugados == 0
