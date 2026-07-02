from app.extensions import db


class Fase(db.Model):
    __tablename__ = "fase"

    id = db.Column(db.Integer, primary_key=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categoria.id"), nullable=False)

    # grupos | repechaje | cuartos | semifinal | final
    tipo = db.Column(db.String(40), nullable=False)
    orden = db.Column(db.Integer, nullable=False)

    # pendiente | en_curso | finalizada
    estado = db.Column(db.String(20), default="pendiente")

    # Si el número de equipos de esta fase es impar, uno pasa de fecha (bye)
    bye_equipo_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=True)
    bye_equipo = db.relationship("Equipo")

    partidos = db.relationship(
        "Partido", backref="fase", cascade="all, delete-orphan"
    )


class Partido(db.Model):
    __tablename__ = "partido"

    id = db.Column(db.Integer, primary_key=True)
    fase_id = db.Column(db.Integer, db.ForeignKey("fase.id"), nullable=False)

    equipo_local_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=False)
    equipo_visitante_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=False)

    marcador_local = db.Column(db.Integer, nullable=True)
    marcador_visitante = db.Column(db.Integer, nullable=True)

    fecha = db.Column(db.DateTime, nullable=True)
    jornada = db.Column(db.Integer, nullable=True)

    es_vuelta = db.Column(db.Boolean, default=False)
    partido_ida_id = db.Column(db.Integer, db.ForeignKey("partido.id"), nullable=True)

    # pendiente | jugado | wo_local | wo_visitante
    estado = db.Column(db.String(20), default="pendiente")
    es_wo_por_retiro = db.Column(db.Boolean, default=False)

    # Si terminó empatado y es eliminación directa (no ida/vuelta), aquí se
    # guarda el ganador definido por penales u otro criterio manual.
    ganador_definido_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=True)
    ganador_definido = db.relationship("Equipo", foreign_keys=[ganador_definido_id])

    equipo_local = db.relationship("Equipo", foreign_keys=[equipo_local_id])
    equipo_visitante = db.relationship("Equipo", foreign_keys=[equipo_visitante_id])

    eventos = db.relationship(
        "EventoPartido", backref="partido", cascade="all, delete-orphan"
    )


class EventoPartido(db.Model):
    __tablename__ = "evento_partido"

    id = db.Column(db.Integer, primary_key=True)
    partido_id = db.Column(db.Integer, db.ForeignKey("partido.id"), nullable=False)
    jugador_id = db.Column(db.Integer, db.ForeignKey("jugador.id"), nullable=False)

    # gol | autogol | tarjeta_amarilla | tarjeta_roja
    tipo = db.Column(db.String(30), nullable=False)
    minuto = db.Column(db.Integer, nullable=True)

    jugador = db.relationship("Jugador")
