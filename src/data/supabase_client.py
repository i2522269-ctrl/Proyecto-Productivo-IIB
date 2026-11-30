from functools import lru_cache

import pandas as pd
from sqlalchemy import create_engine, text

from src.config.settings import BRONZE_TABLES, DB_URL


@lru_cache(maxsize=1)
def get_engine():
    if not DB_URL:
        raise RuntimeError("Falta la variable de entorno SUPABASE_DB_URL")
    return create_engine(DB_URL, pool_pre_ping=True)


def validar_tabla(tabla):
    if tabla not in BRONZE_TABLES:
        raise ValueError(f"Tabla no permitida: {tabla}")
    return tabla


def contar_registros(tabla):
    tabla = validar_tabla(tabla)
    consulta = text(f"SELECT count(*) FROM bronze.{tabla}")
    with get_engine().connect() as conn:
        return conn.execute(consulta).scalar_one()


def listar_fuentes(tabla):
    tabla = validar_tabla(tabla)
    consulta = text(
        f"SELECT DISTINCT _source_file FROM bronze.{tabla} "
        "WHERE _source_file IS NOT NULL ORDER BY _source_file"
    )
    with get_engine().connect() as conn:
        return [fila[0] for fila in conn.execute(consulta).fetchall()]


def listar_registros(tabla, fuente=None, limite=500):
    tabla = validar_tabla(tabla)
    if fuente:
        consulta = text(
            f"SELECT * FROM bronze.{tabla} "
            "WHERE _source_file = :fuente "
            "ORDER BY id_ingesta DESC LIMIT :limite"
        )
        params = {"fuente": fuente, "limite": limite}
    else:
        consulta = text(
            f"SELECT * FROM bronze.{tabla} "
            "ORDER BY id_ingesta DESC LIMIT :limite"
        )
        params = {"limite": limite}
    with get_engine().connect() as conn:
        return pd.read_sql_query(consulta, con=conn, params=params)
