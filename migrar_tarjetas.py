from app import create_app
from app.extensions import db
from app.models import EventoPartido, Sancion, Jugador

app = create_app()

with app.app_context():
    # Buscar todos los eventos de tarjetas que no tienen sanción asociada
    eventos_tarjetas = EventoPartido.query.filter(
        EventoPartido.tipo.in_(["tarjeta_amarilla", "tarjeta_roja")
    ).all()
    
    creadas = 0
    
    for evento in eventos_tarjetas:
        # Verificar si ya existe una sanción para este evento
        sancion_existente = Sancion.query.filter_by(partido_id=evento.partido_id, jugador_id=evento.jugador_id).first()
        
        if not sancion_existente:
            jugador = Jugador.query.get(evento.jugador_id)
            
            tipo_sancion = "Tarjeta Amarilla" if evento.tipo == "tarjeta_amarilla" else "Tarjeta Roja"
            monto = 3000 if evento.tipo == "tarjeta_amarilla" else 5000
            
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
    print(f"Migración completada! Se crearon {creadas} sanciones.")