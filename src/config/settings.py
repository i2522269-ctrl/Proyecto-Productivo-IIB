RANDOM_STATE = 42
TARGET = "target_riesgo_alto_4sem"
MODEL_PATH = "models/model.pkl"
ENCODERS_PATH = "models/encoders.pkl"
THRESHOLD_PATH = "models/threshold_rf_sin_lote29.pkl"
PREDICTION_TABLE = "gold_ml.dataset_prediccion"
OUTPUT_PATH = "models/predicciones_dataset.csv"
MODELO_UTILIZADO = "random_forest_4sem_sin_lote29_v1"

FEATURES = [
    "tamano_lote_cabezas",
    "distancia_centro_veterinario_km",
    "cobertura_vacunacion_pct",
    "dias_desde_desparasitacion",
    "casos_respiratorios",
    "casos_diarreicos",
    "temperatura_min_c",
    "temperatura_media_c",
    "temperatura_max_c",
    "humedad_relativa_pct",
    "precipitacion_semanal_mm",
    "condicion_pastura_indice",
    "indice_ndvi_satelital",
    "consumo_ms_kg_animal_dia",
    "agua_l_animal_dia",
    "actividad_sensor_indice",
    "condicion_corporal_prom",
    "precio_leche_local_s_kg",
    "media_movil_4s_temperatura",
    "media_movil_4s_pastura",
    "media_movil_4s_condicion_corporal",
    "semana_sin",
    "semana_cos",
    "animales_nuevos_30d",
    "lote_sensorizado",
    "uso_registro_digital",
]

COLUMNAS_FEATURES_A_COPIAR = [
    "id_lote",
    "fecha",
    "distrito",
    "categoria_zootecnica",
    "raza_predominante",
    "altitud_msnm",
    "distancia_centro_veterinario_km",
    "tamano_lote_cabezas",
    "lote_sensorizado",
    "uso_registro_digital",
    "cobertura_vacunacion_pct",
    "dias_desde_desparasitacion",
    "animales_nuevos_30d",
    "casos_respiratorios",
    "casos_diarreicos",
    "temperatura_min_c",
    "temperatura_media_c",
    "temperatura_max_c",
    "humedad_relativa_pct",
    "precipitacion_semanal_mm",
    "condicion_pastura_indice",
    "indice_ndvi_satelital",
    "consumo_ms_kg_animal_dia",
    "agua_l_animal_dia",
    "actividad_sensor_indice",
    "condicion_corporal_prom",
    "precio_leche_local_s_kg",
    "semana_sin",
    "semana_cos",
    "media_movil_4s_pastura",
    "media_movil_4s_condicion_corporal",
    "media_movil_4s_temperatura",
]
