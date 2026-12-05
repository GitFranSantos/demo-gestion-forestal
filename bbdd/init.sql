-- Crea la tabla de fincas y resultados del análisis catastral.
CREATE TABLE fincas (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre TEXT NOT NULL,
    geometria TEXT NOT NULL,
    crs TEXT NOT NULL,
    superficie_ha DOUBLE PRECISION NOT NULL,
    parcelas JSONB NOT NULL,
    capas JSONB NOT NULL,
    geometria_mapa JSONB NOT NULL,

    CONSTRAINT uq_finca_geometria_crs UNIQUE (geometria, crs)
);