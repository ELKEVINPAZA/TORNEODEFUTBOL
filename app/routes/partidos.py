from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.extensions import db
from app.models import Partido, EventoPartido, Fase, Jugador, Sancion, Configuracion
from app.utils import parsear_fecha, formatear_fecha

partidos_bp = Blueprint("partidos", __name__)


@partidos_bp.route("/fase/<int:fase_id>")
@login_required
def listar(fase_id):
    fase = Fase.query.get_or_404(fase_id)
    
    # Obtener parámetros de la URL
    ordenar_por = request.args.get("ordenar_por", "fecha")  # fecha o jornada
    orden = request.args.get("orden", "asc")  # asc o desc
    filtro_fecha = request.args.get("filtro_fecha", "")
    
    # Query base
    query = Partido.query.filter_by(fase_id=fase_id)
    
    # Aplicar filtro de fecha si está presente
    if filtro_fecha:
        fecha_filtro = parsear_fecha(filtro_fecha)
        if fecha_filtro:
            query = query.filter(
                db.func.date(Partido.fecha) == fecha_filtro.date()
            )
    
    # Aplicar ordenamiento
    if ordenar_por == "jornada":
        if orden == "desc":
            query = query.order_by(Partido.jornada.desc())
        else:
            query = query.order_by(Partido.jornada)
    else:  # fecha
        if orden == "desc":
            query = query.order_by(Partido.fecha.desc().nullslast(), Partido.jornada)
        else:
            query = query.order_by(Partido.fecha.asc().nullsfirst(), Partido.jornada)
    
    partidos = query.all()
    
    return render_template(
        "partidos/listar.html", 
        fase=fase, 
        partidos=partidos,
        formatear_fecha=formatear_fecha,
        ordenar_por=ordenar_por,
        orden=orden,
        filtro_fecha=filtro_fecha
    )


@partidos_bp.route("/<int:partido_id>/resultado", methods=["GET", "POST"])
@login_required
def cargar_resultado(partido_id):
    partido = Partido.query.get_or_404(partido_id)

    if partido.estado in ("wo_local", "wo_visitante"):
        flash("Este partido quedó resuelto por W.O. (retiro de equipo) y no se puede editar aquí.")
        return redirect(url_for("partidos.listar", fase_id=partido.fase_id))

    if request.method == "POST":
        partido.marcador_local = int(request.form["marcador_local"])
        partido.marcador_visitante = int(request.form["marcador_visitante"])
        partido.fecha = parsear_fecha(request.form.get("fecha"))
        partido.estado = "jugado"
        db.session.commit()
        flash("Resultado guardado.")
        return redirect(url_for("partidos.cargar_eventos", partido_id=partido.id))

    return render_template("partidos/resultado.html", partido=partido, formatear_fecha=formatear_fecha)


@partidos_bp.route("/<int:partido_id>/definir-ganador", methods=["POST"])
@login_required
def definir_ganador_empate(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    ganador_id = int(request.form["ganador_id"])
    if ganador_id not in (partido.equipo_local_id, partido.equipo_visitante_id):
        flash("Equipo inválido.")
    else:
        partido.ganador_definido_id = ganador_id
        db.session.commit()
        flash("Ganador del empate registrado.")
    return redirect(url_for("partidos.listar", fase_id=partido.fase_id))


@partidos_bp.route("/<int:partido_id>/eventos", methods=["GET", "POST"])
@login_required
def cargar_eventos(partido_id):
    partido = Partido.query.get_or_404(partido_id)
    jugadores_local = Jugador.query.filter_by(
        equipo_id=partido.equipo_local_id, estado="activo"
    ).all()
    jugadores_visitante = Jugador.query.filter_by(
        equipo_id=partido.equipo_visitante_id, estado="activo"
    ).all()

    if request.method == "POST":
        jugador_id = int(request.form["jugador_id"])
        tipo_evento = request.form["tipo"]
        
        # Crear evento
        evento = EventoPartido(
            partido_id=partido.id,
            jugador_id=jugador_id,
            tipo=tipo_evento,
            minuto=request.form.get("minuto") or None,
        )
        db.session.add(evento)
        
        # Si es tarjeta, crear sanción automáticamente
        if tipo_evento in ["tarjeta_amarilla", "tarjeta_roja"]:
            jugador = Jugador.query.get(jugador_id)
            tipo_sancion = "Tarjeta Amarilla" if tipo_evento == "tarjeta_amarilla" else "Tarjeta Roja"
            
            # Inicializar configuraciones si no existen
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
            
            # Obtener montos desde la configuración
            monto_amarilla = Configuracion.query.filter_by(clave="monto_tarjeta_amarilla").first()
            monto_roja = Configuracion.query.filter_by(clave="monto_tarjeta_roja").first()
            
            monto = int(monto_amarilla.valor) if tipo_evento == "tarjeta_amarilla" else int(monto_roja.valor)
            
            sancion = Sancion(
                jugador_id=jugador_id,
                equipo_id=jugador.equipo_id,
                tipo=tipo_sancion,
                monto=monto,
                partido_id=partido.id,
                pagada=False
            )
            db.session.add(sancion)
            flash(f"{tipo_sancion} registrada y sanción creada automáticamente.")
        
        db.session.commit()
        return redirect(url_for("partidos.cargar_eventos", partido_id=partido.id))

    return render_template(
        "partidos/eventos.html",
        partido=partido,
        jugadores_local=jugadores_local,
        jugadores_visitante=jugadores_visitante,
        eventos=partido.eventos,
    )
