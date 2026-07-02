import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "cambia-esto-en-produccion")

    # En Supabase: Project Settings -> Database -> Connection string (URI)
    # Ejemplo: postgresql://postgres:[PASSWORD]@db.xxxx.supabase.co:5432/postgres
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///torneo_local.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
