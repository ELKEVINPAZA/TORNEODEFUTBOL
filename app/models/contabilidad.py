from app.extensions import db


class Pago(db.Model):
    __tablename__ = "pago"

    id = db.Column(db.Integer, primary_key=True)
    equipo_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=False)

    # inscripcion | abono | multa_tarjeta | sancion
    tipo = db.Column(db.String(30), nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    fecha = db.Column(db.Date, nullable=False)

    # pagado | pendiente | parcial
    estado = db.Column(db.String(20), default="pagado")
    descripcion = db.Column(db.String(255), nullable=True)


class Sancion(db.Model):
    __tablename__ = "sancion"

    id = db.Column(db.Integer, primary_key=True)
    jugador_id = db.Column(db.Integer, db.ForeignKey("jugador.id"), nullable=True)
    equipo_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=True)

    tipo = db.Column(db.String(120), nullable=False)
    monto = db.Column(db.Numeric(10, 2), default=0)
    partido_id = db.Column(db.Integer, db.ForeignKey("partido.id"), nullable=True)
    pagada = db.Column(db.Boolean, default=False)

    jugador = db.relationship("Jugador")
    equipo = db.relationship("Equipo")
    partido = db.relationship("Partido")
