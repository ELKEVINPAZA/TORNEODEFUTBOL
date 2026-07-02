# Gestor de Torneo de Fútbol 11

Aplicación web para gestionar torneos de fútbol 11 con equipos, partidos, goleadores, tabla de posiciones y gestión de sanciones.

## 🚀 Deployment GRATIS y Permanente (Render + SQLite)

Vamos a usar **Render** — es 100% gratis, tiene persistencia de datos (nunca se pierde tu información) y funciona desde cualquier dispositivo.

### 📋 Paso 1: Subir tu código a GitHub
1. Crea una cuenta en [GitHub](https://github.com) (gratuita)
2. Crea un nuevo repositorio (puedes llamarlo `torneo-futbol`)
3. Sube tu código a GitHub usando Git o la interfaz web

### 🖥️ Paso 2: Desplegar en Render
1. Crea una cuenta en [Render](https://render.com) (gratuita, solo necesita email)
2. Haz click en **"New +"** → **"Web Service"**
3. Conecta tu cuenta de GitHub y selecciona tu repositorio
4. Configura el servicio:
   - **Name**: `torneo-futbol` (o el nombre que quieras)
   - **Region**: Elige la más cercana a ti (ej: São Paulo para Latinoamérica)
   - **Branch**: `main` (o la rama que uses)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --workers=4 --bind 0.0.0.0:$PORT run:app`
5. Haz click en **"Create Web Service"**

### 💾 Paso 3: Agregar Persistencia de Datos (IMPORTANTE!)
Para que tu base de datos NO SE PIERDA cuando Render reinicie la app:
1. En el dashboard de tu servicio en Render, ve a la pestaña **"Disks"**
2. Haz click en **"Add Disk"**
3. Configura:
   - **Name**: `data`
   - **Mount Path**: `/var/data`
   - **Size**: `1 GB` (más que suficiente)
4. Ve a la pestaña **"Environment"** → **"Environment Variables"**
5. Agrega una variable:
   - **Key**: `DATABASE_URL`
   - **Value**: `sqlite:////var/data/torneo.db`
6. También agrega una variable segura para `SECRET_KEY` (usa una cadena larga aleatoria):
   - **Key**: `SECRET_KEY`
   - **Value**: `tu-clave-secreta-muy-larga-aleatoria`

### 🔄 Paso 4: Migrar tu base de datos existente (si tienes datos locales)
1. Copia tu archivo `torneo_local.db` (o el que uses) a tu computadora
2. En Render, ve a **"Shell"** en el menú de tu servicio
3. Usa un cliente SFTP como FileZilla (o un comando) para subir tu archivo a `/var/data/torneo.db`
4. Reinicia el servicio en Render

### 📱 ¡Listo!
Tu aplicación estará disponible en una URL como `https://torneo-futbol.onrender.com` y podrás acceder desde cualquier teléfono, tablet o PC.

---

## 🛠️ Funcionalidades
- ✅ Gestión de torneos y categorías
- ✅ Equipos y jugadores
- ✅ Partidos y resultados
- ✅ Tabla de posiciones automática
- ✅ Goleadores y valla menos vencida
- ✅ Tarjetas y sanciones automáticas
- ✅ Exportar tablas a Excel y PNG (con plantillas personalizadas!)
- ✅ Ordenamiento y filtro por fecha en partidos
- ✅ Sistema de login seguro
- ✅ Panel de configuración de montos

## 💻 Ejecutar Localmente
1. Instala las dependencias: `pip install -r requirements.txt`
2. Ejecuta la app: `python run.py`
3. Abre tu navegador en `http://127.0.0.1:5000`
