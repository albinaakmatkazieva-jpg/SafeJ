-- Catalog table for SafeJ. Data: ai/data/processed/properties.csv
CREATE TABLE IF NOT EXISTS properties (
    id                BIGINT PRIMARY KEY,         -- = listing_id in the AI module (/match returns it)
    title             TEXT NOT NULL,
    description       TEXT,
    property_type     VARCHAR(20) NOT NULL,       -- cafe, shop, salon, office, warehouse, medical, other
    property_type_ru  VARCHAR(50),
    district          VARCHAR(255),
    address           VARCHAR(255),
    lat               DOUBLE PRECISION,
    lon               DOUBLE PRECISION,
    area_m2           NUMERIC(10,1) NOT NULL,
    price_kgs         INTEGER NOT NULL,           -- per month
    price_per_m2      INTEGER,
    floor             INTEGER,
    floors_total      INTEGER,
    owner_type        VARCHAR(20),                -- собственник / агентство / empty
    main_photo        TEXT,
    photos            TEXT,                       -- URLs separated by spaces
    power_kw          NUMERIC(8,1),
    separate_entrance BOOLEAN,                    -- NULL = not specified
    first_line        BOOLEAN,
    ventilation       BOOLEAN,
    bathroom          BOOLEAN,
    water_sewage      BOOLEAN,
    gas               BOOLEAN,
    three_phase       BOOLEAN,
    parking           BOOLEAN,
    air_conditioning  BOOLEAN,
    renovated         BOOLEAN,
    source            VARCHAR(20),                -- house.kg / lalafo
    source_url        TEXT,
    date_posted       DATE
);

-- Import (psql):
-- \copy properties FROM 'ai/data/processed/properties.csv' WITH (FORMAT csv, HEADER true, NULL '')
