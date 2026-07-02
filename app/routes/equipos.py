from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.extensions import db
from app.models import Equipo, Jugador, Categoria
from app.services.gestion_equipos import (
    retirar_equipo, reactivar_equipo, puede_agregar_equipo_a_fixture
)

equipos_bp = Blueprint("equipos", __name__)


@equipos_bp.route("/categoria/<int:categoria_id>/nuevo", methods=["GET", "POST"])
def nuevo_equipo(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)

    if request.method == "POST":
        equipo = Equipo(categoria_id=categoria_id, nombre=request.form["nombre"])
        db.session.add(equipo)
        db.session.commit()

        if not puede_agregar_equipo_a_fixture(categoria_id):
            flash(
                f"{equipo.nombre} fue agregado, pero la fase de grupos ya "
                "está en curso. Decide manualmente cómo encajarlo en el calendario."
            )
        else:
            flash(f"{equipo.nombre} agregado. Puedes generar/regenerar el fixture.")

        return redirect(url_for("main.ver_categoria", categoria_id=categoria_id))

    return render_template("equipos/nuevo.html", categoria=categoria)


@equipos_bp.route("/<int:equipo_id>/editar", methods=["GET", "POST"])
def editar_equipo(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)

    if request.method == "POST":
        equipo.nombre = request.form["nombre"]
        db.session.commit()
        flash(f"Equipo actualizado: {equipo.nombre}")
        return redirect(url_for("main.ver_categoria", categoria_id=equipo.categoria_id))

    return render_template("equipos/editar.html", equipo=equipo)


@equipos_bp.route("/<int:equipo_id>/retirar", methods=["POST"])
def retirar(equipo_id):
    equipo, afectados = retirar_equipo(equipo_id)
    flash(
        f"{equipo.nombre} fue retirado. {len(afectados)} partido(s) pendientes "
        "se marcaron como W.O. (3 puntos para el rival)."
    )
    return redirect(url_for("main.ver_categoria", categoria_id=equipo.categoria_id))


@equipos_bp.route("/<int:equipo_id>/reactivar", methods=["POST"])
@login_required
def reactivar(equipo_id):
    equipo, afectados = reactivar_equipo(equipo_id)
    flash(f"{equipo.nombre} fue reactivado. {len(afectados)} partido(s) revertidos a pendiente.")
    return redirect(url_for("main.ver_categoria", categoria_id=equipo.categoria_id))


@equipos_bp.route("/<int:equipo_id>/jugadores", methods=["GET", "POST"])
def jugadores(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)

    if request.method == "POST":
        db.session.add(Jugador(
            equipo_id=equipo_id,
            nombre=request.form["nombre"],
            numero=request.form.get("numero") or None,
        ))
        db.session.commit()
        flash("Jugador agregado!")
        return redirect(url_for("equipos.jugadores", equipo_id=equipo_id))

    return render_template("equipos/jugadores.html", equipo=equipo)


@equipos_bp.route("/jugador/<int:jugador_id>/editar", methods=["GET", "POST"])
def editar_jugador(jugador_id):
    jugador = Jugador.query.get_or_404(jugador_id)

    if request.method == "POST":
        jugador.nombre = request.form["nombre"]
        jugador.numero = request.form.get("numero") or None
        db.session.commit()
        flash("Jugador actualizado!")
        return redirect(url_for("equipos.jugadores", equipo_id=jugador.equipo_id))

    return render_template("equipos/editar_jugador.html", jugador=jugador)


@equipos_bp.route("/jugador/<int:jugador_id>/eliminar", methods=["POST"])
@login_required
def eliminar_jugador(jugador_id):
    jugador = Jugador.query.get_or_404(jugador_id)
    equipo_id = jugador.equipo_id
    db.session.delete(jugador)
    db.session.commit()
    flash("Jugador eliminado!")
    return redirect(url_for("equipos.jugadores", equipo_id=equipo_id))
