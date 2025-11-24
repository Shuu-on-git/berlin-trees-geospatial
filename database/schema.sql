-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Table for Berlin Districts (Bezirke)
CREATE TABLE IF NOT EXISTS districts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    geometry GEOMETRY(Polygon, 25833) -- ETRS89 / UTM zone 33N (EPSG:25833)
);

CREATE INDEX IF NOT EXISTS idx_districts_geom ON districts USING GIST (geometry);

-- Table for Trees (Baumbestand)
CREATE TABLE IF NOT EXISTS trees (
    id SERIAL PRIMARY KEY,
    gml_id VARCHAR(255) UNIQUE,
    species VARCHAR(255),
    year_planted INTEGER,
    height FLOAT,
    trunk_circumference FLOAT,
    crown_diameter FLOAT,
    geometry GEOMETRY(Point, 25833) -- ETRS89 / UTM zone 33N (EPSG:25833)
);

CREATE INDEX IF NOT EXISTS idx_trees_geom ON trees USING GIST (geometry);
