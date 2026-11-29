import os
import pickle

import numpy as np
import pandas as pd
from psycopg2.extras import execute_values

from src.config.settings import (
    COLUMNAS_FEATURES_A_COPIAR,
    ENCODERS_PATH,
    FEATURES,
    MODELO_UTILIZADO,
    MODEL_PATH,
    OUTPUT_PATH,
    PREDICTION_TABLE,
    TARGET,
    THRESHOLD_PATH,
)
from utils.database import get_connection


def cargar_modelo():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"No existe el modelo: {MODEL_PATH}")
    with open(MODEL_PATH, "rb") as archivo:
        return pickle.load(archivo)


def cargar_encoders():
    if not os.path.exists(ENCODERS_PATH):
        raise FileNotFoundError(f"No existen los encoders: {ENCODERS_PATH}")
    with open(ENCODERS_PATH, "rb") as archivo:
        return pickle.load(archivo)


def cargar_umbral():
    if not os.path.exists(THRESHOLD_PATH):
        raise FileNotFoundError(f"No existe el archivo de umbral: {THRESHOLD_PATH}")
    with open(THRESHOLD_PATH, "rb") as archivo:
        umbral = float(pickle.load(archivo))
    if not 0 < umbral < 1:
        raise ValueError(f"El umbral cargado no es válido: {umbral}")
    return umbral


def transformar_features(X, encoders):
    X = X.copy()
    for columna, encoder in encoders.items():
        if columna not in X.columns:
            raise ValueError(f"La columna {columna} requerida por el encoder no existe")
        mapping = {clase: i for i, clase in enumerate(encoder.classes_)}
        X[columna] = X[columna].astype(str).map(mapping).fillna(-1).astype(int)
    return X


def preparar_nulos(X):
    X = X.copy()
    if "actividad_sensor_indice" in X.columns:
        X["actividad_sensor_indice"] = X["actividad_sensor_indice"].fillna(-1)
    return X


def validar_features(df):
    faltantes = [columna for columna in FEATURES if columna not in df.columns]
    if faltantes:
        raise ValueError("Faltan columnas requeridas: " + ", ".join(faltantes))


def validar_identificadores(df):
    requeridas = ["id_lote", "fecha"]
    faltantes = [columna for columna in requeridas if columna not in df.columns]
    if faltantes:
        raise ValueError("Faltan identificadores: " + ", ".join(faltantes))
    duplicados = int(df.duplicated(subset=requeridas).sum())
    if duplicados:
        raise ValueError(f"Se encontraron {duplicados} filas duplicadas para id_lote y fecha")


def convertir_a_python(valor):
    if pd.isna(valor):
        return None
    if isinstance(valor, np.generic):
        return valor.item()
    return valor


def guardar_en_supabase(df_prediccion, y_proba, y_pred, umbral):
    columnas_insert = COLUMNAS_FEATURES_A_COPIAR + [
        "modelo_utilizado",
        "umbral_utilizado",
        "probabilidad_riesgo_predicha",
        "riesgo_alto_predicho",
    ]
    filas = []
    for i in range(len(df_prediccion)):
        fila = [
            convertir_a_python(df_prediccion.iloc[i][columna])
            for columna in COLUMNAS_FEATURES_A_COPIAR
        ]
        fila.extend(
            [
                MODELO_UTILIZADO,
                float(umbral),
                float(y_proba[i]),
                bool(y_pred[i]),
            ]
        )
        filas.append(tuple(convertir_a_python(valor) for valor in fila))

    columnas_sql = ", ".join(columnas_insert)
    placeholders = ", ".join(["%s"] * len(columnas_insert))
    query = f"""
        INSERT INTO gold_ml.predicciones ({columnas_sql})
        VALUES %s
        ON CONFLICT (id_lote, fecha, modelo_utilizado)
        DO UPDATE SET
            probabilidad_riesgo_predicha = EXCLUDED.probabilidad_riesgo_predicha,
            riesgo_alto_predicho = EXCLUDED.riesgo_alto_predicho,
            umbral_utilizado = EXCLUDED.umbral_utilizado,
            predicho_en = now()
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            execute_values(cur, query, filas, template=f"({placeholders})")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def realizar_prediccion():
    conn = get_connection()
    try:
        df = pd.read_sql(f"SELECT * FROM {PREDICTION_TABLE} ORDER BY id_lote, fecha", conn)
    finally:
        conn.close()

    if df.empty:
        raise ValueError(f"{PREDICTION_TABLE} está vacío")
    if TARGET in df.columns:
        raise ValueError(f"{PREDICTION_TABLE} no debe contener la variable objetivo")

    validar_features(df)
    validar_identificadores(df)

    model = cargar_modelo()
    encoders = cargar_encoders()
    umbral = cargar_umbral()

    if hasattr(model, "n_features_in_") and model.n_features_in_ != len(FEATURES):
        raise ValueError(
            f"La cantidad de features no coincide: modelo={model.n_features_in_}, configuración={len(FEATURES)}"
        )

    X = preparar_nulos(df[FEATURES].copy())
    X = transformar_features(X, encoders)

    if list(X.columns) != list(FEATURES):
        raise ValueError("El orden de las columnas codificadas no coincide con FEATURES")

    y_proba = model.predict_proba(X)[:, 1]
    y_pred = (y_proba >= umbral).astype(int)

    resultado = df[["id_lote", "fecha"]].copy()
    resultado["probabilidad_riesgo_alto"] = y_proba
    resultado["prediccion_riesgo_alto"] = y_pred
    resultado["nivel_riesgo"] = np.where(y_pred == 1, "ALTO", "BAJO")
    resultado["umbral_utilizado"] = umbral
    resultado["modelo_utilizado"] = MODELO_UTILIZADO

    carpeta = os.path.dirname(OUTPUT_PATH)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    resultado.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

    guardar_en_supabase(df, y_proba, y_pred, umbral)
    return resultado
