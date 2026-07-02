from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Torneo(db.Model):
    __tablename__ = "torneo"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    fecha_inicio = db.Column(db.Date)
    fecha_fin = db.Column(db.Date)
    activo = db.Column(db.Boolean, default=True)

    categorias = db.relationship(
        "Categoria", backref="torneo", cascade="all, delete-orphan"
    )


class Categoria(db.Model):
    __tablename__ = "categoria"

    id = db.Column(db.Integer, primary_key=True)
    torneo_id = db.Column(db.Integer, db.ForeignKey("torneo.id"), nullable=False)
    nombre = db.Column(db.String(80), nullable=False)  # "Libre", "Recreativa"

    # todos_contra_todos_ida | todos_contra_todos_ida_vuelta
    formato_grupos = db.Column(db.String(40), default="todos_contra_todos_ida")
    clasificados_directos = db.Column(db.Integer, default=2)

    # partido_unico | ida_vuelta
    formato_eliminacion = db.Column(db.String(40), default="partido_unico")
    sorteo_eliminacion = db.Column(db.String(40), default="aleatorio")

    # grupos | eliminacion | semifinal | final | finalizado
    estado = db.Column(db.String(40), default="grupos")

    equipos = db.relationship(
        "Equipo", backref="categoria", cascade="all, delete-orphan"
    )
    fases = db.relationship(
        "Fase", backref="categoria", cascade="all, delete-orphan",
        order_by="Fase.orden"
    )


class Equipo(db.Model):
    __tablename__ = "equipo"

    id = db.Column(db.Integer, primary_key=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categoria.id"), nullable=False)
    nombre = db.Column(db.String(120), nullable=False)
    logo_url = db.Column(db.String(255), nullable=True)

    # activo | retirado
    estado = db.Column(db.String(20), default="activo")
    fecha_inscripcion = db.Column(db.Date, default=datetime.utcnow)
    fecha_retiro = db.Column(db.Date, nullable=True)

    jugadores = db.relationship(
        "Jugador", backref="equipo", cascade="all, delete-orphan"
    )
    pagos = db.relationship("Pago", backref="equipo", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Equipo {self.nombre}>"


class Jugador(db.Model):
    __tablename__ = "jugador"

    id = db.Column(db.Integer, primary_key=True)
    equipo_id = db.Column(db.Integer, db.ForeignKey("equipo.id"), nullable=False)
    nombre = db.Column(db.String(120), nullable=False)
    numero = db.Column(db.Integer, nullable=True)
    estado = db.Column(db.String(20), default="activo")  # activo | inactivo
