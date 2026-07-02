from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os

def crear_imagen_tabla_posiciones(titulo_categoria, tabla_posiciones):
    """Crea la imagen de tabla de posiciones usando la plantilla personalizada"""
    
    # Ruta a la plantilla
    plantilla_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'static',
        'templates',
        'tabla_posiciones.png'
    )
    
    # Cargar plantilla
    img = Image.open(plantilla_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    
    # Configurar fuentes (ajusta tamaños según necesites)
    try:
        fuente_datos = ImageFont.truetype("arialbd.ttf", 22)     # Fuente negrita para datos
    except:
        fuente_datos = ImageFont.load_default()
    
    # --------------------------
    # Escribir la tabla de posiciones
    # --------------------------
    color_datos = "#ffffff"  # Blanco
    
    # Posición inicial para la fila 1 (ajusta según necesites)
    y_inicial = 455
    alto_fila = 60  # Espacio entre filas
    
    # Coordenadas X de cada columna (ajusta según necesites)
    columnas_x = {
        "equipo": 200,
        "pj": 420,
        "pg": 495,
        "pe": 570,
        "pp": 645,
        "gf": 720,
        "gc": 795,
        "dg": 870,
        "pts": 955
    }
    
    # Escribir cada fila (máximo 11 equipos, como la plantilla)
    for i, fila in enumerate(tabla_posiciones[:11]):
        y_actual = y_inicial + (i * alto_fila)
        
        # Nombre del equipo
        texto_equipo = fila["equipo"].nombre
        draw.text((columnas_x["equipo"], y_actual), texto_equipo, fill=color_datos, font=fuente_datos)
        
        # PJ
        draw.text((columnas_x["pj"], y_actual), str(fila["pj"]), fill=color_datos, font=fuente_datos)
        
        # PG
        draw.text((columnas_x["pg"], y_actual), str(fila["pg"]), fill=color_datos, font=fuente_datos)
        
        # PE
        draw.text((columnas_x["pe"], y_actual), str(fila["pe"]), fill=color_datos, font=fuente_datos)
        
        # PP
        draw.text((columnas_x["pp"], y_actual), str(fila["pp"]), fill=color_datos, font=fuente_datos)
        
        # GF
        draw.text((columnas_x["gf"], y_actual), str(fila["gf"]), fill=color_datos, font=fuente_datos)
        
        # GC
        draw.text((columnas_x["gc"], y_actual), str(fila["gc"]), fill=color_datos, font=fuente_datos)
        
        # DG
        draw.text((columnas_x["dg"], y_actual), str(fila["dg"]), fill=color_datos, font=fuente_datos)
        
        # PTS
        draw.text((columnas_x["pts"], y_actual), str(fila["pts"]), fill=color_datos, font=fuente_datos)
    
    # Convertir a PNG y retornar
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def crear_imagen_tabla_goleadores(titulo_categoria, tabla_goleadores):
    """Crea la imagen de goleadores usando la plantilla personalizada (top 15)"""
    
    # Ruta a la plantilla
    plantilla_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'static',
        'templates',
        'tabla_goleadores.png'
    )
    
    # Cargar plantilla (si no existe, usamos la función genérica temporalmente)
    if not os.path.exists(plantilla_path):
        return crear_imagen_tabla(
            f"Goleadores - {titulo_categoria}",
            ["#", "Jugador", "Equipo", "Goles"],
            [[i+1, item["jugador"].nombre, item["jugador"].equipo.nombre, item["goles"]] 
             for i, item in enumerate(tabla_goleadores[:15])],
            color_cabecera="27ae60"
        )
    
    # Cargar plantilla
    img = Image.open(plantilla_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    
    # Configurar fuentes (ajusta tamaños según necesites)
    try:
        fuente_datos = ImageFont.truetype("arialbd.ttf", 22)     # Fuente negrita para datos
    except:
        fuente_datos = ImageFont.load_default()
    
    # --------------------------
    # Escribir la tabla de goleadores
    # --------------------------
    color_datos = "#ffffff"  # Blanco
    
    # --- Ajusta estas coordenadas según tu plantilla de goleadores ---
    y_inicial = 405       # Posición inicial de la primera fila
    alto_fila = 41.5        # Espacio entre filas
    
    columnas_x = {
        "pos": 80,
        "jugador": 185,
        "equipo": 538,
        "goles": 876
    }
    
    # Escribir cada fila (top 15)
    for i, item in enumerate(tabla_goleadores[:15]):
        y_actual = y_inicial + (i * alto_fila)
        
        # Posición (1-15) - quitar si la plantilla ya lo tiene
        # texto_pos = str(i + 1)
        # draw.text((columnas_x["pos"], y_actual), texto_pos, fill=color_datos, font=fuente_datos)
        
        # Nombre del jugador
        texto_jugador = item["jugador"].nombre
        draw.text((columnas_x["jugador"], y_actual), texto_jugador, fill=color_datos, font=fuente_datos)
        
        # Equipo
        texto_equipo = item["jugador"].equipo.nombre
        draw.text((columnas_x["equipo"], y_actual), texto_equipo, fill=color_datos, font=fuente_datos)
        
        # Goles
        texto_goles = str(item["goles"])
        draw.text((columnas_x["goles"], y_actual), texto_goles, fill=color_datos, font=fuente_datos)
    
    # Convertir a PNG y retornar
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def crear_imagen_tabla_valla(titulo_categoria, tabla_valla):
    """Crea la imagen de valla menos vencida usando la plantilla personalizada"""
    
    # Ruta a la plantilla
    plantilla_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'static',
        'templates',
        'tabla_valla.png'
    )
    
    # Cargar plantilla (si no existe, usamos la función genérica temporalmente)
    if not os.path.exists(plantilla_path):
        return crear_imagen_tabla(
            f"Valla Menos Vencida - {titulo_categoria}",
            ["#", "Equipo", "PJ", "Goles en Contra"],
            [[i+1, item["equipo"].nombre, item["pj"], item["gc"]] 
             for i, item in enumerate(tabla_valla)],
            color_cabecera="e67e22"
        )
    
    # Cargar plantilla
    img = Image.open(plantilla_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    
    # Configurar fuentes (ajusta tamaños según necesites)
    try:
        fuente_datos = ImageFont.truetype("arialbd.ttf", 22)     # Fuente negrita para datos
    except:
        fuente_datos = ImageFont.load_default()
    
    # --------------------------
    # Escribir la tabla de valla menos vencida
    # --------------------------
    color_datos = "#ffffff"  # Blanco
    
    # --- Ajusta estas coordenadas según tu plantilla de valla ---
    y_inicial = 450       # Posición inicial de la primera fila
    alto_fila = 53        # Espacio entre filas
    
    columnas_x = {
        "pos": 80,
        "equipo": 190,
        "pj": 745,
        "gc": 890
    }
    
    # Escribir cada fila
    for i, item in enumerate(tabla_valla):
        y_actual = y_inicial + (i * alto_fila)
        
        # Posición (1-...) - quitar si la plantilla ya lo tiene
        # texto_pos = str(i + 1)
        # draw.text((columnas_x["pos"], y_actual), texto_pos, fill=color_datos, font=fuente_datos)
        
        # Nombre del equipo
        texto_equipo = item["equipo"].nombre
        draw.text((columnas_x["equipo"], y_actual), texto_equipo, fill=color_datos, font=fuente_datos)
        
        # PJ
        draw.text((columnas_x["pj"], y_actual), str(item["pj"]), fill=color_datos, font=fuente_datos)
        
        # Goles en contra
        draw.text((columnas_x["gc"], y_actual), str(item["gc"]), fill=color_datos, font=fuente_datos)
    
    # Convertir a PNG y retornar
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def crear_imagen_tabla(titulo, encabezados, filas, color_texto="2c3e50", color_cabecera="3498db"):
    """Función original (fallback si no hay plantillas personalizadas)"""
    ANCHO_CELDA_ANCHO = 200
    ANCHO_CELDA_CHICA = 100
    ALTO_CELDA = 60
    MARGEN = 60
    
    anchos_columnas = []
    for encabezado in encabezados:
        if encabezado in ["Equipo", "Jugador"]:
            anchos_columnas.append(ANCHO_CELDA_ANCHO)
        else:
            anchos_columnas.append(ANCHO_CELDA_CHICA)
    
    ancho_total = 2 * MARGEN + sum(anchos_columnas)
    alto_total = MARGEN + 120 + (len(filas) + 1) * ALTO_CELDA + MARGEN
    
    try:
        fuente_titulo = ImageFont.truetype("arial.ttf", 42)
        fuente_encabezado = ImageFont.truetype("arialbd.ttf", 20)
        fuente_texto = ImageFont.truetype("arial.ttf", 18)
    except:
        fuente_titulo = ImageFont.load_default()
        fuente_encabezado = ImageFont.load_default()
        fuente_texto = ImageFont.load_default()
    
    img = Image.new("RGB", (ancho_total, alto_total), "#f0f2f5")
    draw = ImageDraw.Draw(img)
    
    draw.rectangle((0, 0, ancho_total, 120 + MARGEN), fill="#" + color_cabecera)
    
    bbox_titulo = draw.textbbox((0, 0), titulo, font=fuente_titulo)
    w_titulo, h_titulo = bbox_titulo[2] - bbox_titulo[0], bbox_titulo[3] - bbox_titulo[1]
    x_titulo = (ancho_total - w_titulo) // 2
    y_titulo = MARGEN + (120 - h_titulo) // 2
    draw.text((x_titulo, y_titulo), titulo, fill="white", font=fuente_titulo)
    
    y_actual = MARGEN + 120
    x_actual = MARGEN
    
    for i, encabezado in enumerate(encabezados):
        ancho_celda = anchos_columnas[i]
        x_final = x_actual + ancho_celda
        
        draw.rectangle((x_actual, y_actual, x_final, y_actual + ALTO_CELDA), fill="#" + color_texto)
        
        bbox = draw.textbbox((0, 0), encabezado, font=fuente_encabezado)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x_centrado = x_actual + (ancho_celda - w) // 2
        y_centrado = y_actual + (ALTO_CELDA - h) // 2
        draw.text((x_centrado, y_centrado), encabezado, fill="white", font=fuente_encabezado)
        
        x_actual += ancho_celda
    
    y_actual += ALTO_CELDA
    for i, fila in enumerate(filas):
        x_actual = MARGEN
        color_fondo = "#ffffff" if i % 2 == 0 else "#f8f9fa"
        
        for j, valor in enumerate(fila):
            ancho_celda = anchos_columnas[j]
            x_final = x_actual + ancho_celda
            
            draw.rectangle((x_actual, y_actual, x_final, y_actual + ALTO_CELDA), fill=color_fondo)
            
            texto = str(valor)
            bbox = draw.textbbox((0, 0), texto, font=fuente_texto)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            
            if j == 1:
                x_texto = x_actual + 15
            else:
                x_texto = x_actual + ancho_celda - w - 15
            y_texto = y_actual + (ALTO_CELDA - h) // 2
            
            draw.text((x_texto, y_texto), texto, fill="#" + color_texto, font=fuente_texto)
            
            x_actual += ancho_celda
        y_actual += ALTO_CELDA
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer
