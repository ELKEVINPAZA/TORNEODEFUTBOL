# Gestor de Torneo de Fútbol 11

Aplicación web para gestionar torneos de fútbol 11 con equipos, partidos, goleadores, tabla de posiciones y gestión de sanciones.

---

## 🚀 DEPLOYMENT 100% GRATIS Y PERMANENTE (SUPABASE + RENDER)

Esta guía es para que lo hagas TÚ MISMO, sin necesidad de saber nada de código. ¡Paso a paso!

### 📌 ¿Qué necesitamos?
- **Supabase**: Base de datos GRATUITA y PERMANENTE (500MB, más que suficiente)
- **Render**: Hosting GRATIS para tu app web
- **GitHub**: Para guardar tu código (también GRATIS)

---

## 📋 PASO 1: Crear cuenta en GitHub y subir tu código

1. **Abre GitHub**: Ve a [https://github.com](https://github.com)
2. **Crea una cuenta**: Haz clic en "Sign up" y sigue los pasos (usa tu email)
3. **Crea un nuevo repositorio**:
   - Haz clic en el botón **"+"** (arriba a la derecha) → **"New repository"**
   - En **Repository name**: escribe `torneo-futbol` (o cualquier nombre)
   - Deja todo lo demás como está y haz clic en **"Create repository"**
4. **Sube tus archivos a GitHub**:
   - En la página de tu repositorio, haz clic en **"uploading an existing file"**
   - Arrastra TODOS los archivos de tu carpeta del torneo (excepto la carpeta `venv` si la tienes)
   - Haz clic en **"Commit changes"**

---

## 📋 PASO 2: Crear base de datos en Supabase (GRATIS)

1. **Abre Supabase**: Ve a [https://supabase.com](https://supabase.com)
2. **Crea una cuenta**: Haz clic en "Start your project" y usa tu cuenta de GitHub
3. **Crea un nuevo proyecto**:
   - Haz clic en **"New Project"**
   - **Name**: `torneo-futbol`
   - **Database Password**: Escribe una contraseña SEGURA y GUÁRDALA BIEN (no la pierdas!)
   - **Region**: Elige la más cercana a ti (ej: São Paulo para Latinoamérica)
   - Haz clic en **"Create new project"**
4. **Espera a que se cree**: Tarda ~2 minutos
5. **Obtén la URL de tu base de datos**:
   - Cuando esté listo, ve a **Project Settings** (icono de ⚙️ arriba a la derecha)
   - En el menú de la izquierda, elige **Database**
   - Busca la sección **Connection string** → **URI**
   - Copia esa URL (se ve algo así: `postgresql://postgres:tucontraseña@db.xxxxxx.supabase.co:5432/postgres`)

---

## 📋 PASO 3: Subir tu app a Render (GRATIS)

1. **Abre Render**: Ve a [https://render.com](https://render.com)
2. **Crea una cuenta**: Usa tu cuenta de GitHub
3. **Crea un nuevo Web Service**:
   - Haz clic en **"New +"** → **"Web Service"**
   - Conecta tu cuenta de GitHub (si te pide permiso, dale "Allow")
   - Busca tu repositorio `torneo-futbol` y haz clic en **"Connect"**
4. **Configura tu servicio**:
   - **Name**: `torneo-futbol` (o el nombre que quieras)
   - **Region**: Elige la misma que usaste en Supabase (ej: São Paulo)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --workers=4 --bind 0.0.0.0:$PORT run:app`
5. **Agrega las variables de entorno (IMPORTANTE!)**:
   - Haz clic en **"Advanced"** → **"Add Environment Variable"**
   - Agrega estas dos variables:
     1. **Key**: `DATABASE_URL`
        **Value**: Pega la URL que copiaste de Supabase
     2. **Key**: `SECRET_KEY`
        **Value**: Escribe una cadena larga y aleatoria (ej: `kjsdf9834hiuhrf9834yt9834ytrfhui34`)
6. **Lanza tu app**:
   - Haz clic en **"Create Web Service"**
   - Espera ~5 minutos a que se termine de configurar

---

## 📋 PASO 4: Migrar tus datos LOCALES a la nube (si ya tienes información)

Si ya tienes equipos, partidos, etc., en tu PC:

1. **Abre tu app LOCAL** (http://127.0.0.1:5000) y asegúrate que todo esté bien
2. **Descarga una herramienta para migrar**:
   - Ve a [https://dbeaver.io](https://dbeaver.io) → Descarga DBeaver Community (es GRATIS)
3. **Conecta DBeaver a tu base de datos LOCAL**:
   - Abre DBeaver → **Database** → **New Database Connection**
   - Elige **SQLite** → Siguiente
   - En **Path**: Busca tu archivo `torneo_local.db`
   - Haz clic en **Finish**
4. **Conecta DBeaver a tu base de datos de Supabase**:
   - **Database** → **New Database Connection**
   - Elige **PostgreSQL** → Siguiente
   - Completa:
     - **Host**: Copia el host de Supabase (se ve algo así: `db.xxxxxx.supabase.co`)
     - **Database**: `postgres`
     - **Username**: `postgres`
     - **Password**: La contraseña que escribiste en Supabase
     - **Port**: `5432`
   - Haz clic en **Finish**
5. **Copia tus datos**:
   - En la conexión LOCAL, haz clic derecho en **Tables** → **Export Data**
   - Elige todas las tablas y exporta como SQL
   - En la conexión de SUPABASE, abre un editor SQL y ejecuta el script exportado

---

## 📱 ¡LISTO!
Cuando Render termine, verás una URL como `https://torneo-futbol.onrender.com`

- Abre esa URL en cualquier dispositivo: teléfono, tablet, PC
- Tus datos están GUARDADOS PERMANENTEMENTE en Supabase
- ¡Nunca se pierden!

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
