CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

GRANT USAGE ON SCHEMA bronze, silver, gold TO anon, authenticated, service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA bronze, silver, gold GRANT ALL ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA silver, gold GRANT SELECT ON TABLES TO anon, authenticated;

CREATE TABLE IF NOT EXISTS bronze.dim_lote_raw (
    id_ingesta BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_lote TEXT,
    distrito TEXT,
    categoria_zootecnica TEXT,
    raza_predominante TEXT,
    altitud_msnm TEXT,
    distancia_centro_veterinario_km TEXT,
    lote_sensorizado TEXT,
    tamano_lote_promedio TEXT,
    pct_uso_registro_digital TEXT,
    _source_file TEXT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS bronze.monitoreo_semanal_raw (
    id_ingesta BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_lote TEXT,
    fecha TEXT,
    tamano_lote_cabezas TEXT,
    distancia_centro_veterinario_km TEXT,
    uso_registro_digital TEXT,
    animales_nuevos_30d TEXT,
    lote_sensorizado TEXT,
    cobertura_vacunacion_pct TEXT,
    dias_desde_desparasitacion TEXT,
    casos_respiratorios TEXT,
    casos_diarreicos TEXT,
    temperatura_min_c TEXT,
    temperatura_media_c TEXT,
    temperatura_max_c TEXT,
    humedad_relativa_pct TEXT,
    precipitacion_semanal_mm TEXT,
    condicion_pastura_indice TEXT,
    indice_ndvi_satelital TEXT,
    consumo_ms_kg_animal_dia TEXT,
    agua_l_animal_dia TEXT,
    condicion_corporal_prom TEXT,
    precio_leche_local_s_kg TEXT,
    actividad_sensor_indice TEXT,
    media_movil_4s_temperatura TEXT,
    media_movil_4s_pastura TEXT,
    media_movil_4s_condicion_corporal TEXT,
    semana_sin TEXT,
    semana_cos TEXT,
    thi TEXT,
    frio_x_cc TEXT,
    amplitud_termica_c TEXT,
    casos_totales TEXT,
    casos_por_100_animales TEXT,
    delta_cc_vs_mm4s TEXT,
    delta_pastura_vs_mm4s TEXT,
    deficit_cc TEXT,
    lag1_casos_totales TEXT,
    muertes_semana TEXT,
    animales_graves_semana TEXT,
    episodio_riesgo_alto_sem TEXT,
    target_riesgo_alto_4sem TEXT,
    _source_file TEXT NOT NULL,
    _ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE bronze.monitoreo_semanal_raw
    ADD COLUMN IF NOT EXISTS muertes_semana TEXT,
    ADD COLUMN IF NOT EXISTS animales_graves_semana TEXT,
    ADD COLUMN IF NOT EXISTS episodio_riesgo_alto_sem TEXT,
    ADD COLUMN IF NOT EXISTS target_riesgo_alto_4sem TEXT;

CREATE OR REPLACE FUNCTION silver._txt(value TEXT)
RETURNS TEXT AS $$
SELECT NULLIF(btrim(value), '');
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION silver._num(value TEXT)
RETURNS NUMERIC AS $$
SELECT NULLIF(NULLIF(lower(btrim(value)), ''), 'nan')::numeric;
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION silver._int(value TEXT)
RETURNS INTEGER AS $$
SELECT NULLIF(NULLIF(lower(btrim(value)), ''), 'nan')::integer;
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION silver._date(value TEXT)
RETURNS DATE AS $$
SELECT NULLIF(NULLIF(lower(btrim(value)), ''), 'nan')::date;
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION silver._bool(value TEXT)
RETURNS BOOLEAN AS $$
SELECT coalesce(silver._int(value), 0) = 1;
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION silver._bool_nullable(value TEXT)
RETURNS BOOLEAN AS $$
SELECT CASE
    WHEN NULLIF(NULLIF(lower(btrim(value)), ''), 'nan') IS NULL THEN NULL
    ELSE coalesce(silver._num(value), 0) = 1
END;
$$ LANGUAGE sql IMMUTABLE;

CREATE TABLE IF NOT EXISTS silver.cat_distrito (
    id_distrito SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver.cat_categoria_zootecnica (
    id_categoria SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver.cat_raza (
    id_raza SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS silver.dim_lote (
    id_lote VARCHAR(20) PRIMARY KEY,
    id_distrito SMALLINT NOT NULL REFERENCES silver.cat_distrito(id_distrito),
    id_categoria SMALLINT NOT NULL REFERENCES silver.cat_categoria_zootecnica(id_categoria),
    id_raza SMALLINT NOT NULL REFERENCES silver.cat_raza(id_raza),
    altitud_msnm NUMERIC(6,1) NOT NULL CHECK (altitud_msnm > 0),
    distancia_centro_veterinario_km NUMERIC(5,2) NOT NULL CHECK (distancia_centro_veterinario_km >= 0),
    lote_sensorizado BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS silver.fact_monitoreo_semanal (
    id_lote VARCHAR(20) NOT NULL REFERENCES silver.dim_lote(id_lote) ON DELETE CASCADE,
    fecha DATE NOT NULL,
    tamano_lote_cabezas SMALLINT NOT NULL CHECK (tamano_lote_cabezas > 0),
    uso_registro_digital BOOLEAN NOT NULL,
    animales_nuevos_30d SMALLINT NOT NULL DEFAULT 0 CHECK (animales_nuevos_30d >= 0),
    cobertura_vacunacion_pct NUMERIC(5,2) NOT NULL CHECK (cobertura_vacunacion_pct BETWEEN 0 AND 100),
    dias_desde_desparasitacion SMALLINT NOT NULL CHECK (dias_desde_desparasitacion >= 0),
    casos_respiratorios SMALLINT NOT NULL DEFAULT 0 CHECK (casos_respiratorios >= 0),
    casos_diarreicos SMALLINT NOT NULL DEFAULT 0 CHECK (casos_diarreicos >= 0),
    temperatura_min_c NUMERIC(5,2) NOT NULL,
    temperatura_media_c NUMERIC(5,2) NOT NULL,
    temperatura_max_c NUMERIC(5,2) NOT NULL,
    humedad_relativa_pct NUMERIC(5,2) NOT NULL CHECK (humedad_relativa_pct BETWEEN 0 AND 100),
    precipitacion_semanal_mm NUMERIC(6,2) NOT NULL CHECK (precipitacion_semanal_mm >= 0),
    condicion_pastura_indice NUMERIC(5,2) NOT NULL CHECK (condicion_pastura_indice BETWEEN 0 AND 100),
    indice_ndvi_satelital NUMERIC(4,3) NOT NULL CHECK (indice_ndvi_satelital BETWEEN -1 AND 1),
    consumo_ms_kg_animal_dia NUMERIC(5,2) NOT NULL CHECK (consumo_ms_kg_animal_dia >= 0),
    agua_l_animal_dia NUMERIC(5,2) NOT NULL CHECK (agua_l_animal_dia >= 0),
    condicion_corporal_prom NUMERIC(3,2) NOT NULL CHECK (condicion_corporal_prom BETWEEN 1.00 AND 5.00),
    precio_leche_local_s_kg NUMERIC(5,2) NOT NULL CHECK (precio_leche_local_s_kg >= 0),
    actividad_sensor_indice NUMERIC(5,2) NULL,
    muertes_semana SMALLINT NOT NULL DEFAULT 0 CHECK (muertes_semana >= 0),
    animales_graves_semana SMALLINT NOT NULL DEFAULT 0 CHECK (animales_graves_semana >= 0),
    episodio_riesgo_alto_sem BOOLEAN NOT NULL DEFAULT FALSE,
    target_riesgo_alto_4sem BOOLEAN NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (id_lote, fecha),
    CONSTRAINT chk_rango_termico CHECK (temperatura_min_c <= temperatura_media_c AND temperatura_media_c <= temperatura_max_c)
);

ALTER TABLE silver.fact_monitoreo_semanal
    ADD COLUMN IF NOT EXISTS muertes_semana SMALLINT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS animales_graves_semana SMALLINT NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS episodio_riesgo_alto_sem BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS target_riesgo_alto_4sem BOOLEAN NULL;

CREATE INDEX IF NOT EXISTS idx_silver_fact_fecha ON silver.fact_monitoreo_semanal(fecha);

CREATE OR REPLACE FUNCTION silver.sp_procesar_bronze_a_silver()
RETURNS VOID AS $$
BEGIN
    INSERT INTO silver.cat_distrito (nombre)
    SELECT DISTINCT silver._txt(distrito)
    FROM bronze.dim_lote_raw
    WHERE silver._txt(distrito) IS NOT NULL
    ON CONFLICT (nombre) DO NOTHING;

    INSERT INTO silver.cat_categoria_zootecnica (nombre)
    SELECT DISTINCT silver._txt(categoria_zootecnica)
    FROM bronze.dim_lote_raw
    WHERE silver._txt(categoria_zootecnica) IS NOT NULL
    ON CONFLICT (nombre) DO NOTHING;

    INSERT INTO silver.cat_raza (nombre)
    SELECT DISTINCT silver._txt(raza_predominante)
    FROM bronze.dim_lote_raw
    WHERE silver._txt(raza_predominante) IS NOT NULL
    ON CONFLICT (nombre) DO NOTHING;

    INSERT INTO silver.dim_lote (
        id_lote,
        id_distrito,
        id_categoria,
        id_raza,
        altitud_msnm,
        distancia_centro_veterinario_km,
        lote_sensorizado,
        updated_at
    )
    SELECT DISTINCT ON (silver._txt(b.id_lote))
        silver._txt(b.id_lote),
        d.id_distrito,
        c.id_categoria,
        r.id_raza,
        silver._num(b.altitud_msnm),
        silver._num(b.distancia_centro_veterinario_km),
        silver._bool(b.lote_sensorizado),
        now()
    FROM bronze.dim_lote_raw b
    JOIN silver.cat_distrito d ON d.nombre = silver._txt(b.distrito)
    JOIN silver.cat_categoria_zootecnica c ON c.nombre = silver._txt(b.categoria_zootecnica)
    JOIN silver.cat_raza r ON r.nombre = silver._txt(b.raza_predominante)
    WHERE silver._txt(b.id_lote) IS NOT NULL
      AND silver._num(b.altitud_msnm) > 0
      AND silver._num(b.distancia_centro_veterinario_km) >= 0
    ORDER BY silver._txt(b.id_lote), b.id_ingesta DESC
    ON CONFLICT (id_lote) DO UPDATE SET
        id_distrito = excluded.id_distrito,
        id_categoria = excluded.id_categoria,
        id_raza = excluded.id_raza,
        altitud_msnm = excluded.altitud_msnm,
        distancia_centro_veterinario_km = excluded.distancia_centro_veterinario_km,
        lote_sensorizado = excluded.lote_sensorizado,
        updated_at = now();

    INSERT INTO silver.fact_monitoreo_semanal (
        id_lote,
        fecha,
        tamano_lote_cabezas,
        uso_registro_digital,
        animales_nuevos_30d,
        cobertura_vacunacion_pct,
        dias_desde_desparasitacion,
        casos_respiratorios,
        casos_diarreicos,
        temperatura_min_c,
        temperatura_media_c,
        temperatura_max_c,
        humedad_relativa_pct,
        precipitacion_semanal_mm,
        condicion_pastura_indice,
        indice_ndvi_satelital,
        consumo_ms_kg_animal_dia,
        agua_l_animal_dia,
        condicion_corporal_prom,
        precio_leche_local_s_kg,
        actividad_sensor_indice,
        muertes_semana,
        animales_graves_semana,
        episodio_riesgo_alto_sem,
        target_riesgo_alto_4sem,
        updated_at
    )
    SELECT DISTINCT ON (silver._txt(f.id_lote), silver._date(f.fecha))
        silver._txt(f.id_lote),
        silver._date(f.fecha),
        silver._int(f.tamano_lote_cabezas),
        silver._bool(f.uso_registro_digital),
        coalesce(silver._int(f.animales_nuevos_30d), 0),
        silver._num(f.cobertura_vacunacion_pct),
        silver._int(f.dias_desde_desparasitacion),
        coalesce(silver._int(f.casos_respiratorios), 0),
        coalesce(silver._int(f.casos_diarreicos), 0),
        silver._num(f.temperatura_min_c),
        silver._num(f.temperatura_media_c),
        silver._num(f.temperatura_max_c),
        silver._num(f.humedad_relativa_pct),
        silver._num(f.precipitacion_semanal_mm),
        silver._num(f.condicion_pastura_indice),
        silver._num(f.indice_ndvi_satelital),
        silver._num(f.consumo_ms_kg_animal_dia),
        silver._num(f.agua_l_animal_dia),
        silver._num(f.condicion_corporal_prom),
        silver._num(f.precio_leche_local_s_kg),
        CASE WHEN l.lote_sensorizado THEN silver._num(f.actividad_sensor_indice) ELSE NULL END,
        coalesce(silver._int(f.muertes_semana), 0),
        coalesce(silver._int(f.animales_graves_semana), 0),
        silver._bool(f.episodio_riesgo_alto_sem),
        silver._bool_nullable(f.target_riesgo_alto_4sem),
        now()
    FROM bronze.monitoreo_semanal_raw f
    JOIN silver.dim_lote l ON l.id_lote = silver._txt(f.id_lote)
    WHERE silver._txt(f.id_lote) IS NOT NULL
      AND silver._date(f.fecha) IS NOT NULL
      AND silver._int(f.tamano_lote_cabezas) > 0
      AND silver._num(f.cobertura_vacunacion_pct) BETWEEN 0 AND 100
      AND silver._int(f.dias_desde_desparasitacion) >= 0
      AND silver._num(f.temperatura_min_c) IS NOT NULL
      AND silver._num(f.temperatura_media_c) IS NOT NULL
      AND silver._num(f.temperatura_max_c) IS NOT NULL
      AND silver._num(f.temperatura_min_c) <= silver._num(f.temperatura_media_c)
      AND silver._num(f.temperatura_media_c) <= silver._num(f.temperatura_max_c)
      AND silver._num(f.humedad_relativa_pct) BETWEEN 0 AND 100
      AND silver._num(f.precipitacion_semanal_mm) >= 0
      AND silver._num(f.condicion_pastura_indice) BETWEEN 0 AND 100
      AND silver._num(f.indice_ndvi_satelital) BETWEEN -1 AND 1
      AND silver._num(f.consumo_ms_kg_animal_dia) >= 0
      AND silver._num(f.agua_l_animal_dia) >= 0
      AND silver._num(f.condicion_corporal_prom) BETWEEN 1.00 AND 5.00
      AND silver._num(f.precio_leche_local_s_kg) >= 0
    ORDER BY silver._txt(f.id_lote), silver._date(f.fecha), f.id_ingesta DESC
    ON CONFLICT (id_lote, fecha) DO UPDATE SET
        tamano_lote_cabezas = excluded.tamano_lote_cabezas,
        uso_registro_digital = excluded.uso_registro_digital,
        animales_nuevos_30d = excluded.animales_nuevos_30d,
        cobertura_vacunacion_pct = excluded.cobertura_vacunacion_pct,
        dias_desde_desparasitacion = excluded.dias_desde_desparasitacion,
        casos_respiratorios = excluded.casos_respiratorios,
        casos_diarreicos = excluded.casos_diarreicos,
        temperatura_min_c = excluded.temperatura_min_c,
        temperatura_media_c = excluded.temperatura_media_c,
        temperatura_max_c = excluded.temperatura_max_c,
        humedad_relativa_pct = excluded.humedad_relativa_pct,
        precipitacion_semanal_mm = excluded.precipitacion_semanal_mm,
        condicion_pastura_indice = excluded.condicion_pastura_indice,
        indice_ndvi_satelital = excluded.indice_ndvi_satelital,
        consumo_ms_kg_animal_dia = excluded.consumo_ms_kg_animal_dia,
        agua_l_animal_dia = excluded.agua_l_animal_dia,
        condicion_corporal_prom = excluded.condicion_corporal_prom,
        precio_leche_local_s_kg = excluded.precio_leche_local_s_kg,
        actividad_sensor_indice = excluded.actividad_sensor_indice,
        muertes_semana = excluded.muertes_semana,
        animales_graves_semana = excluded.animales_graves_semana,
        episodio_riesgo_alto_sem = excluded.episodio_riesgo_alto_sem,
        target_riesgo_alto_4sem = excluded.target_riesgo_alto_4sem,
        updated_at = now();
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW gold.vw_dim_lote_resumen AS
SELECT
    l.id_lote,
    d.nombre AS distrito,
    c.nombre AS categoria_zootecnica,
    r.nombre AS raza_predominante,
    l.altitud_msnm,
    l.distancia_centro_veterinario_km,
    l.lote_sensorizado::INT AS lote_sensorizado,
    ROUND(AVG(f.tamano_lote_cabezas), 1) AS tamano_lote_promedio,
    ROUND(AVG(f.uso_registro_digital::INT) * 100, 2) AS pct_uso_registro_digital
FROM silver.dim_lote l
JOIN silver.cat_distrito d ON l.id_distrito = d.id_distrito
JOIN silver.cat_categoria_zootecnica c ON l.id_categoria = c.id_categoria
JOIN silver.cat_raza r ON l.id_raza = r.id_raza
LEFT JOIN silver.fact_monitoreo_semanal f ON l.id_lote = f.id_lote
GROUP BY
    l.id_lote,
    d.nombre,
    c.nombre,
    r.nombre,
    l.altitud_msnm,
    l.distancia_centro_veterinario_km,
    l.lote_sensorizado;

CREATE OR REPLACE VIEW gold.vw_siprem_ampliado_v2 AS
WITH base_calculada AS (
    SELECT
        f.id_lote,
        f.fecha,
        f.tamano_lote_cabezas,
        l.distancia_centro_veterinario_km,
        f.uso_registro_digital::INT AS uso_registro_digital,
        f.animales_nuevos_30d,
        l.lote_sensorizado::INT AS lote_sensorizado,
        f.cobertura_vacunacion_pct,
        f.dias_desde_desparasitacion,
        f.casos_respiratorios,
        f.casos_diarreicos,
        f.temperatura_min_c,
        f.temperatura_media_c,
        f.temperatura_max_c,
        f.humedad_relativa_pct,
        f.precipitacion_semanal_mm,
        f.condicion_pastura_indice,
        f.indice_ndvi_satelital,
        f.consumo_ms_kg_animal_dia,
        f.agua_l_animal_dia,
        f.condicion_corporal_prom,
        f.precio_leche_local_s_kg,
        f.actividad_sensor_indice,
        f.muertes_semana,
        f.animales_graves_semana,
        f.episodio_riesgo_alto_sem::INT AS episodio_riesgo_alto_sem,
        f.target_riesgo_alto_4sem::INT AS target_riesgo_alto_4sem,
        ROUND(AVG(f.temperatura_media_c) OVER (
            PARTITION BY f.id_lote ORDER BY f.fecha ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ), 2) AS media_movil_4s_temperatura,
        ROUND(AVG(f.condicion_pastura_indice) OVER (
            PARTITION BY f.id_lote ORDER BY f.fecha ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ), 2) AS media_movil_4s_pastura,
        ROUND(AVG(f.condicion_corporal_prom) OVER (
            PARTITION BY f.id_lote ORDER BY f.fecha ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ), 2) AS media_movil_4s_condicion_corporal,
        ROUND(SIN(2 * PI() * EXTRACT(WEEK FROM f.fecha)::double precision / 52.0)::numeric, 4) AS semana_sin,
        ROUND(COS(2 * PI() * EXTRACT(WEEK FROM f.fecha)::double precision / 52.0)::numeric, 4) AS semana_cos,
        (f.casos_respiratorios + f.casos_diarreicos) AS casos_totales
    FROM silver.fact_monitoreo_semanal f
    JOIN silver.dim_lote l ON f.id_lote = l.id_lote
)
SELECT
    id_lote,
    fecha,
    tamano_lote_cabezas,
    distancia_centro_veterinario_km,
    uso_registro_digital,
    animales_nuevos_30d,
    lote_sensorizado,
    cobertura_vacunacion_pct,
    dias_desde_desparasitacion,
    casos_respiratorios,
    casos_diarreicos,
    temperatura_min_c,
    temperatura_media_c,
    temperatura_max_c,
    humedad_relativa_pct,
    precipitacion_semanal_mm,
    condicion_pastura_indice,
    indice_ndvi_satelital,
    consumo_ms_kg_animal_dia,
    agua_l_animal_dia,
    condicion_corporal_prom,
    precio_leche_local_s_kg,
    actividad_sensor_indice,
    media_movil_4s_temperatura,
    media_movil_4s_pastura,
    media_movil_4s_condicion_corporal,
    semana_sin,
    semana_cos,
    ROUND((0.8 * temperatura_media_c + (humedad_relativa_pct / 100.0) * (temperatura_media_c - 14.4) + 46.4)::numeric, 2) AS thi,
    ROUND(((temperatura_media_c - 18.0) * (condicion_corporal_prom - 3.0))::numeric, 3) AS frio_x_cc,
    ROUND((temperatura_max_c - temperatura_min_c)::numeric, 2) AS amplitud_termica_c,
    casos_totales,
    ROUND(((casos_totales::numeric / tamano_lote_cabezas) * 100)::numeric, 2) AS casos_por_100_animales,
    ROUND((condicion_corporal_prom - media_movil_4s_condicion_corporal)::numeric, 2) AS delta_cc_vs_mm4s,
    ROUND((condicion_pastura_indice - media_movil_4s_pastura)::numeric, 2) AS delta_pastura_vs_mm4s,
    GREATEST(0::numeric, ROUND((3.0 - condicion_corporal_prom)::numeric, 2)) AS deficit_cc,
    LAG(casos_totales, 1) OVER (PARTITION BY id_lote ORDER BY fecha) AS lag1_casos_totales,
    muertes_semana,
    animales_graves_semana,
    episodio_riesgo_alto_sem,
    target_riesgo_alto_4sem
FROM base_calculada;

CREATE OR REPLACE VIEW gold.vw_siprem_26vars AS
SELECT
    id_lote,
    fecha,
    tamano_lote_cabezas,
    distancia_centro_veterinario_km,
    uso_registro_digital,
    animales_nuevos_30d,
    lote_sensorizado,
    cobertura_vacunacion_pct,
    dias_desde_desparasitacion,
    casos_respiratorios,
    casos_diarreicos,
    temperatura_min_c,
    temperatura_media_c,
    temperatura_max_c,
    humedad_relativa_pct,
    precipitacion_semanal_mm,
    condicion_pastura_indice,
    indice_ndvi_satelital,
    consumo_ms_kg_animal_dia,
    agua_l_animal_dia,
    condicion_corporal_prom,
    precio_leche_local_s_kg,
    actividad_sensor_indice,
    media_movil_4s_temperatura,
    media_movil_4s_pastura,
    media_movil_4s_condicion_corporal,
    semana_sin,
    semana_cos
FROM gold.vw_siprem_ampliado_v2;

CREATE OR REPLACE VIEW gold.vw_siprem_entrenamiento AS
SELECT *
FROM gold.vw_siprem_ampliado_v2
WHERE target_riesgo_alto_4sem IS NOT NULL;

GRANT ALL ON ALL TABLES IN SCHEMA bronze, silver, gold TO service_role;
GRANT SELECT ON ALL TABLES IN SCHEMA silver, gold TO anon, authenticated;
