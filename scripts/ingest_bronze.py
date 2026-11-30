import sys
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.config.settings import ARCHIVOS, DB_URL

DATA_DIR = BASE_DIR / "data"
load_dotenv(BASE_DIR / ".env")


def crear_engine():
    if not DB_URL:
        raise RuntimeError("Falta la variable de entorno SUPABASE_DB_URL")
    return create_engine(DB_URL, pool_pre_ping=True)


def preparar_dataframe(ruta):
    df = pd.read_csv(ruta)
    df = df.replace({np.nan: None})
    df = df.astype(object)
    df["_source_file"] = ruta.name
    return df


def main():
    engine = crear_engine()
    totales = {}
    with engine.begin() as conn:
        for nombre_archivo, tabla in ARCHIVOS:
            ruta = DATA_DIR / nombre_archivo
            df = preparar_dataframe(ruta)
            df.to_sql(
                name=tabla,
                con=conn,
                schema="bronze",
                if_exists="append",
                index=False,
                chunksize=200,
            )
            totales[tabla] = len(df)
            print(f"[BRONZE] {len(df)} filas en bronze.{tabla} desde {nombre_archivo}")
        conn.execute(text("SELECT silver.sp_procesar_bronze_a_silver()"))
    print("[SILVER] Normalización completada")
    for tabla, cantidad in totales.items():
        print(f"[RESUMEN] {tabla}={cantidad}")


if __name__ == "__main__":
    main()
