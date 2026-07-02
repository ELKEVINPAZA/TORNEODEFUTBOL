from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_user, login_required, logout_user, current_user
from app.extensions import db
from app.models import Torneo, Categoria, Fase, User
from app.utils import parsear_fecha
from app.services.standings import (
    calcular_tabla, calcular_goleadores, calcular_valla_menos_vencida
)
from app.services.fixtures import generar_fase_grupos
from app.services.exportar import (
    exportar_tabla_excel, exportar_goleadores_excel, exportar_valla_excel
)
from app.services.exportar_imagenes import (
    crear_imagen_tabla, 
    crear_imagen_tabla_posiciones,
    crear_imagen_tabla_goleadores,
    crear_imagen_tabla_valla
)
from app.services.fases_torneo import (
    grupos_completos, cerrar_grupos_y_armar_repechaje, avanzar_a_siguiente_fase,
    fase_activa_lista_para_avanzar
)

main_bp = Blueprint("main", __name__)


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            if User.query.count() == 0:
                user = User(username=username)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                login_user(user)
                flash(f"Usuario {username} creado y sesión iniciada.")
                return redirect(url_for("main.inicio"))
            else:
                flash("Usuario o contraseña incorrectos.")
                return redirect(url_for("main.login"))
        
        if user.check_password(password):
            login_user(user)
            return redirect(url_for("main.inicio"))
        else:
            flash("Usuario o contraseña incorrectos.")
            return redirect(url_for("main.login"))
    
    return render_template("torneo/login.html", no_users=User.query.count() == 0)


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.")
    return redirect(url_for("main.login"))


@main_bp.route("/")
@login_required
def inicio():
    torneo = Torneo.query.filter_by(activo=True).first()
    return render_template("torneo/inicio.html", torneo=torneo)


@main_bp.route("/torneo/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_torneo():
    if request.method == "POST":
        torneo = Torneo(
            nombre=request.form["nombre"],
            fecha_inicio=parsear_fecha(request.form.get("fecha_inicio")),
            fecha_fin=parsear_fecha(request.form.get("fecha_fin")),
        )
        db.session.add(torneo)
        db.session.commit()

        for nombre_cat in ["Libre", "Recreativa"]:
            db.session.add(Categoria(torneo_id=torneo.id, nombre=nombre_cat))
        db.session.commit()

        flash("Torneo creado con categorías Libre y Recreativa.")
        return redirect(url_for("main.inicio"))

    return render_template("torneo/nuevo.html")


@main_bp.route("/categoria/<int:categoria_id>")
def ver_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    tabla = calcular_tabla(categoria_id)
    listo_para_cerrar_grupos = grupos_completos(categoria_id)
    fase_lista = fase_activa_lista_para_avanzar(categoria_id)

    campeon = None
    final = Fase.query.filter_by(categoria_id=categoria_id, tipo="final").first()
    if final and final.partidos and all(p.estado == "jugado" for p in final.partidos):
        p = final.partidos[0]
        if p.marcador_local > p.marcador_visitante:
            campeon = p.equipo_local
        elif p.marcador_visitante > p.marcador_local:
            campeon = p.equipo_visitante

    return render_template(
        "torneo/categoria.html", categoria=categoria, tabla=tabla,
        listo_para_cerrar_grupos=listo_para_cerrar_grupos,
        fase_lista=fase_lista, campeon=campeon,
    )


@main_bp.route("/categoria/<int:categoria_id>/cerrar-grupos", methods=["POST"])
def cerrar_grupos(categoria_id):
    try:
        resultado = cerrar_grupos_y_armar_repechaje(categoria_id)
        directos = ", ".join(e.nombre for e in resultado["directos"])
        if resultado["repechaje_creado"]:
            flash(f"Grupos cerrados. Clasificados directos: {directos}. Repechaje sorteado y creado.")
        else:
            flash(f"Grupos cerrados. Clasificados directos: {directos}. No fue necesario repechaje.")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("main.ver_categoria", categoria_id=categoria_id))


@main_bp.route("/categoria/<int:categoria_id>/avanzar-fase", methods=["POST"])
def avanzar_fase(categoria_id):
    tipo_actual = request.form["tipo_actual"]
    try:
        nueva_fase = avanzar_a_siguiente_fase(categoria_id, tipo_actual)
        flash(f"Fase '{nueva_fase.tipo}' creada con sorteo aleatorio.")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("main.ver_categoria", categoria_id=categoria_id))


@main_bp.route("/categoria/<int:categoria_id>/generar-fixture", methods=["POST"])
def generar_fixture(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    try:
        generar_fase_grupos(categoria)
        flash("Fixture de fase de grupos generado.")
    except ValueError as e:
        flash(str(e))
    return redirect(url_for("main.ver_categoria", categoria_id=categoria_id))


@main_bp.route("/categoria/<int:categoria_id>/goleadores")
@login_required
def goleadores(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_goleadores(categoria_id)
    return render_template("torneo/goleadores.html", categoria=categoria, top=top)


@main_bp.route("/categoria/<int:categoria_id>/valla-menos-vencida")
def valla_menos_vencida(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_valla_menos_vencida(categoria_id)
    return render_template("torneo/valla.html", categoria=categoria, top=top)


@main_bp.route("/categoria/<int:categoria_id>/tabla.xlsx")
def descargar_tabla(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    tabla = calcular_tabla(categoria_id)
    buf = exportar_tabla_excel(categoria.nombre, tabla)
    return send_file(
        buf, as_attachment=True,
        download_name=f"tabla_{categoria.nombre}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@main_bp.route("/categoria/<int:categoria_id>/goleadores.xlsx")
@login_required
def descargar_goleadores(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_goleadores(categoria_id)
    buf = exportar_goleadores_excel(top)
    return send_file(
        buf, as_attachment=True,
        download_name=f"goleadores_{categoria.nombre}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@main_bp.route("/categoria/<int:categoria_id>/valla.xlsx")
def descargar_valla(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_valla_menos_vencida(categoria_id)
    buf = exportar_valla_excel(top)
    return send_file(
        buf, as_attachment=True,
        download_name=f"valla_{categoria.nombre}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@main_bp.route("/categoria/<int:categoria_id>/tabla.png")
@login_required
def descargar_tabla_imagen(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    tabla = calcular_tabla(categoria_id)
    buffer = crear_imagen_tabla_posiciones(categoria.nombre, tabla)
    return send_file(
        buffer, as_attachment=True,
        download_name=f"tabla_{categoria.nombre}.png",
        mimetype="image/png"
    )


@main_bp.route("/categoria/<int:categoria_id>/goleadores.png")
@login_required
def descargar_goleadores_imagen(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_goleadores(categoria_id)
    buffer = crear_imagen_tabla_goleadores(categoria.nombre, top)
    return send_file(
        buffer, as_attachment=True,
        download_name=f"goleadores_{categoria.nombre}.png",
        mimetype="image/png"
    )


@main_bp.route("/categoria/<int:categoria_id>/valla.png")
@login_required
def descargar_valla_imagen(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    top = calcular_valla_menos_vencida(categoria_id)
    buffer = crear_imagen_tabla_valla(categoria.nombre, top)
    return send_file(
        buffer, as_attachment=True,
        download_name=f"valla_{categoria.nombre}.png",
        mimetype="image/png"
    )
