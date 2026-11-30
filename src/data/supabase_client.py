from functools import lru_cache

import pandas as pd
from sqlalchemy import create_engine, text

from src.config.settings import DB_URL, OBJETOS_PERMITIDOS, ORDEN_POR


@lru_cache(maxsize=1)
def get_engine():
    if not DB_URL:
        raise RuntimeError("Falta la variable de entorno SUPABASE_DB_URL")
    return create_engine(DB_URL, pool_pre_ping=True)


def validar_objeto(esquema, nombre):
    permitidos = OBJETOS_PERMITIDOS.get(esquema, {})
    if nombre not in permitidos:
        raise ValueError(f"Objeto no permitido: {esquema}.{nombre}")
    return f"{esquema}.{nombre}"


def normalizar_limite(limite):
    return max(1, min(int(limite), 5000))


def contar_registros(nombre, esquema="bronze"):
    completo = validar_objeto(esquema, nombre)
    consulta = text(f"SELECT count(*) FROM {completo}")
    with get_engine().connect() as conn:
        return conn.execute(consulta).scalar_one()


def listar_fuentes(tabla):
    completo = validar_objeto("bronze", tabla)
    consulta = text(
        f"SELECT DISTINCT _source_file FROM {completo} "
        "WHERE _source_file IS NOT NULL ORDER BY _source_file"
    )
    with get_engine().connect() as conn:
        return [fila[0] for fila in conn.execute(consulta).fetchall()]


def listar_registros(nombre, fuente=None, limite=500, esquema="bronze"):
    completo = validar_objeto(esquema, nombre)
    orden = ORDEN_POR.get(completo, "1")
    limite = normalizar_limite(limite)
    if fuente and esquema != "bronze":
        raise ValueError("El filtro por fuente solo aplica a la capa Bronze")
    if fuente:
        consulta = text(
            f"SELECT * FROM {completo} "
            "WHERE _source_file = :fuente "
            f"ORDER BY {orden} LIMIT :limite"
        )
        params = {"fuente": fuente, "limite": limite}
    else:
        consulta = text(f"SELECT * FROM {completo} ORDER BY {orden} LIMIT :limite")
        params = {"limite": limite}
    with get_engine().connect() as conn:
        return pd.read_sql_query(consulta, con=conn, params=params)
