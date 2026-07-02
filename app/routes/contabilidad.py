from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func
from app.extensions import db
from app.models import Equipo, Pago, Sancion, Categoria, EventoPartido, Jugador, Configuracion
from app.utils import parsear_fecha

contabilidad_bp = Blueprint("contabilidad", __name__)


@contabilidad_bp.route("/categoria/<int:categoria_id>")
def resumen(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    equipos = Equipo.query.filter_by(categoria_id=categoria_id).all()

    resumen_equipos = []
    for e in equipos:
        total_pagado = db.session.query(func.coalesce(func.sum(Pago.monto), 0)).filter(
            Pago.equipo_id == e.id, Pago.estado == "pagado"
        ).scalar()
        total_pendiente = db.session.query(func.coalesce(func.sum(Pago.monto), 0)).filter(
            Pago.equipo_id == e.id, Pago.estado.in_(["pendiente", "parcial"])
        ).scalar()
        resumen_equipos.append({
            "equipo": e, "pagado": total_pagado, "pendiente": total_pendiente
        })

    return render_template(
        "contabilidad/resumen.html", categoria=categoria, resumen=resumen_equipos
    )


@contabilidad_bp.route("/equipo/<int:equipo_id>/pago", methods=["GET", "POST"])
def nuevo_pago(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)

    if request.method == "POST":
        db.session.add(Pago(
            equipo_id=equipo_id,
            tipo=request.form["tipo"],
            monto=request.form["monto"],
            fecha=parsear_fecha(request.form["fecha"]),
            estado=request.form["estado"],
            descripcion=request.form.get("descripcion"),
        ))
        db.session.commit()
        flash("Pago registrado.")
        return redirect(url_for("contabilidad.resumen", categoria_id=equipo.categoria_id))

    return render_template("contabilidad/nuevo_pago.html", equipo=equipo)


@contabilidad_bp.route("/equipo/<int:equipo_id>/sancion", methods=["GET", "POST"])
@login_required
def nueva_sancion(equipo_id):
    equipo = Equipo.query.get_or_404(equipo_id)

    if request.method == "POST":
        db.session.add(Sancion(
            equipo_id=equipo_id,
            jugador_id=request.form.get("jugador_id") or None,
            tipo=request.form["tipo"],
            monto=request.form.get("monto") or 0,
        ))
        db.session.commit()
        flash("Sanción registrada.")
        return redirect(url_for("contabilidad.resumen", categoria_id=equipo.categoria_id))

    return render_template("contabilidad/nueva_sancion.html", equipo=equipo)


@contabilidad_bp.route("/categoria/<int:categoria_id>/tarjetas")
@login_required
def listar_tarjetas(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    equipos = Equipo.query.filter_by(categoria_id=categoria_id).all()
    equipo_ids = [e.id for e in equipos]
    
    sanciones = Sancion.query.filter(Sancion.equipo_id.in_(equipo_ids)).order_by(Sancion.id.desc()).all()
    
    return render_template("contabilidad/tarjetas.html", categoria=categoria, sanciones=sanciones)


@contabilidad_bp.route("/sancion/<int:sancion_id>/marcar-pagada", methods=["POST"])
@login_required
def marcar_sancion_pagada(sancion_id):
    sancion = Sancion.query.get_or_404(sancion_id)
    sancion.pagada = True
    db.session.commit()
    flash("Sanción marcada como pagada.")
    return redirect(url_for("contabilidad.listar_tarjetas", categoria_id=sancion.equipo.categoria_id))


@contabilidad_bp.route("/categoria/<int:categoria_id>/migrar-tarjetas", methods=["POST"])
@login_required
def migrar_tarjetas_existentes(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    equipos = Equipo.query.filter_by(categoria_id=categoria_id).all()
    equipo_ids = [e.id for e in equipos]
    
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
    
    # Obtener todos los partidos de esta categoría
    partidos = []
    for fase in categoria.fases:
        partidos.extend(fase.partidos)
    partido_ids = [p.id for p in partidos]
    
    # Buscar todos los eventos de tarjetas en estos partidos
    eventos_tarjetas = EventoPartido.query.filter(
        EventoPartido.tipo.in_(["tarjeta_amarilla", "tarjeta_roja"]),
        EventoPartido.partido_id.in_(partido_ids)
    ).all()
    
    creadas = 0
    
    for evento in eventos_tarjetas:
        # Verificar si ya existe una sanción para este evento
        sancion_existente = Sancion.query.filter_by(
            partido_id=evento.partido_id,
            jugador_id=evento.jugador_id
        ).first()
        
        if not sancion_existente:
            jugador = Jugador.query.get(evento.jugador_id)
            
            tipo_sancion = "Tarjeta Amarilla" if evento.tipo == "tarjeta_amarilla" else "Tarjeta Roja"
            
            # Obtener montos desde la configuración con valores predeterminados
            monto_amarilla = Configuracion.query.filter_by(clave="monto_tarjeta_amarilla").first()
            monto_roja = Configuracion.query.filter_by(clave="monto_tarjeta_roja").first()
            
            monto = int(monto_amarilla.valor) if evento.tipo == "tarjeta_amarilla" else int(monto_roja.valor)
            
            nueva_sancion = Sancion(
                jugador_id=evento.jugador_id,
                equipo_id=jugador.equipo_id,
                tipo=tipo_sancion,
                monto=monto,
                partido_id=evento.partido_id,
                pagada=False
            )
            db.session.add(nueva_sancion)
            creadas += 1
    
    db.session.commit()
    flash(f"Migración completada! Se crearon {creadas} sanciones.")
    return redirect(url_for("contabilidad.listar_tarjetas", categoria_id=categoria_id))
