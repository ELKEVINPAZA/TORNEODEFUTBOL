from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.extensions import db
from app.models import Configuracion

configuracion_bp = Blueprint("configuracion", __name__)


def get_config(clave, valor_predeterminado):
    config = Configuracion.query.filter_by(clave=clave).first()
    return config.valor if config else valor_predeterminado


def init_configuracion():
    configs_predeterminadas = [
        ("monto_tarjeta_amarilla", "3000", "Monto de multa por tarjeta amarilla"),
        ("monto_tarjeta_roja", "5000", "Monto de multa por tarjeta roja"),
        ("monto_inscripcion_equipo", "400000", "Monto de inscripción de equipo"),
    ]
    
    for clave, valor, descripcion in configs_predeterminadas:
        if not Configuracion.query.filter_by(clave=clave).first():
            nueva_config = Configuracion(clave=clave, valor=valor, descripcion=descripcion)
            db.session.add(nueva_config)
    
    db.session.commit()


@configuracion_bp.route("/")
@login_required
def index():
    init_configuracion()
    configs = Configuracion.query.order_by(Configuracion.clave).all()
    return render_template("configuracion/index.html", configs=configs)


@configuracion_bp.route("/actualizar", methods=["POST"])
@login_required
def actualizar():
    for clave, valor in request.form.items():
        if clave.startswith("config_"):
            clave_real = clave[7:]
            config = Configuracion.query.filter_by(clave=clave_real).first()
            if config:
                config.valor = valor
    
    db.session.commit()
    flash("Configuración actualizada correctamente.")
    return redirect(url_for("configuracion.index"))
