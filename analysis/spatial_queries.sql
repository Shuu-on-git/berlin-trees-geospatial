-- 1. Count trees per district (Spatial Join)
SELECT 
    d.name AS district_name,
    COUNT(t.gml_id) AS tree_count
FROM 
    districts d
LEFT JOIN 
    trees t 
ON 
    ST_Contains(d.geometry, t.geometry)
GROUP BY 
    d.name
ORDER BY 
    tree_count DESC;

-- 2. Calculate Green Space Density (Trees per sq km)
-- Note: ST_Area returns area in map units (square meters for EPSG:25833)
SELECT 
    d.name AS district_name,
    COUNT(t.gml_id) AS tree_count,
    ROUND((ST_Area(d.geometry) / 1000000)::numeric, 2) AS area_sq_km,
    ROUND((COUNT(t.gml_id) / (ST_Area(d.geometry) / 1000000))::numeric, 2) AS trees_per_sq_km
FROM 
    districts d
LEFT JOIN 
    trees t 
ON 
    ST_Contains(d.geometry, t.geometry)
GROUP BY 
    d.name, d.geometry
ORDER BY 
    trees_per_sq_km DESC;

-- 3. Most common tree species per district
WITH SpeciesCounts AS (
    SELECT 
        d.name AS district_name,
        t.species,
        COUNT(t.gml_id) AS count,
        ROW_NUMBER() OVER (PARTITION BY d.name ORDER BY COUNT(t.gml_id) DESC) AS rank
    FROM 
        districts d
    JOIN 
        trees t 
    ON 
        ST_Contains(d.geometry, t.geometry)
    GROUP BY 
        d.name, t.species
)
SELECT 
    district_name,
    species,
    count
FROM 
    SpeciesCounts
WHERE 
    rank = 1
ORDER BY 
    count DESC;
