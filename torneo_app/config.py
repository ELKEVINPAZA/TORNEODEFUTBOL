import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "cambia-esto-en-produccion")

    # Base de datos:
    # - Local: SQLite (para probar en tu PC)
    # - Producción: PostgreSQL (Supabase, GRATIS y PERMANENTE)
    DATABASE_URL = os.environ.get("DATABASE_URL", "")
    
    # Si la URL es la de ejemplo o está vacía, usa SQLite LOCAL
    # if not DATABASE_URL or "TU_PROYECTO" in DATABASE_URL:
    #     SQLALCHEMY_DATABASE_URI = "sqlite:///torneo_local.db"
   #  else:
    #     SQLALCHEMY_DATABASE_URI = DATABASE_URL
        # Corrige el prefijo de URL para PostgreSQL en Render/Supabase
    #     if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
    #         SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
    # SQLALCHEMY_TRACK_MODIFICATIONS = False
