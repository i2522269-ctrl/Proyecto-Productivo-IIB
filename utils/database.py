import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def _valor_requerido(nombre):
    valor = os.getenv(nombre)
    if not valor:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor


def get_connection():
    return psycopg2.connect(
        host=_valor_requerido("SUPABASE_HOST"),
        port=int(os.getenv("SUPABASE_PORT", "5432")),
        database=_valor_requerido("SUPABASE_DB"),
        user=_valor_requerido("SUPABASE_USER"),
        password=_valor_requerido("SUPABASE_PASSWORD"),
        sslmode=os.getenv("SUPABASE_SSLMODE", "require"),
    )
