import geopandas as gpd
from sqlalchemy import create_engine
from geoalchemy2 import Geometry, WKTElement
import os

# Database connection parameters (match docker-compose.yml)
DB_USER = "berlin_user"
DB_PASSWORD = "berlin_password"
DB_HOST = "localhost"
DB_PORT = "5433" # Mapped port
DB_NAME = "berlin_green_spaces"

def load_trees_to_postgis(gpkg_file="berlin_trees.gpkg"):
    """
    Loads the Berlin trees GeoPackage into PostGIS.
    """
    print(f"Reading {gpkg_file}...")
    try:
        gdf = gpd.read_file(gpkg_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    print(f"Loaded {len(gdf)} rows from file.")
    
    # Create SQLAlchemy engine
    db_url = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(db_url)
    
    # Rename columns to match schema if necessary (or let to_postgis handle it)
    # Our schema has: id, gml_id, species, year_planted, height, trunk_circumference, crown_diameter, geometry
    # The WFS data likely has German column names or specific attributes.
    # Let's inspect columns first if we were interactive, but here we'll map common ones.
    # For now, we'll dump the whole table as 'trees_raw' or try to map to 'trees'.
    
    # Let's just load it as a new table 'trees_staging' first to be safe, 
    # or overwrite 'trees' if the columns match.
    # Given we defined a schema, let's try to map.
    
    # Mapping based on typical Berlin WFS output:
    # gml_id -> gml_id
    # art_bot -> species
    # pflanzjahr -> year_planted
    # baumhoehe -> height
    # stammumfang -> trunk_circumference
    # kronendurchmesser -> crown_diameter
    
    column_mapping = {
        'gml_id': 'gml_id',
        'art_bot': 'species',
        'pflanzjahr': 'year_planted',
        'baumhoehe': 'height',
        'stammumfang': 'trunk_circumference',
        'kronendurchmesser': 'crown_diameter'
    }
    
    # Filter and rename
    available_cols = [c for c in column_mapping.keys() if c in gdf.columns]
    gdf_mapped = gdf[available_cols + ['geometry']].copy()
    gdf_mapped = gdf_mapped.rename(columns=column_mapping)
    
    print("Loading data into PostGIS table 'trees'...")
    try:
        gdf_mapped.to_postgis('trees', engine, if_exists='replace', index=False, 
                              dtype={'geometry': Geometry('POINT', srid=25833)})
        print("Data loaded successfully!")
    except Exception as e:
        print(f"Error loading data: {e}")

def load_districts_to_postgis(gpkg_file="berlin_districts.gpkg"):
    """
    Loads the Berlin districts GeoPackage into PostGIS.
    """
    print(f"Reading {gpkg_file}...")
    try:
        gdf = gpd.read_file(gpkg_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    print(f"Loaded {len(gdf)} rows from file.")
    
    # Create SQLAlchemy engine
    db_url = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(db_url)
    
    # Map columns if necessary. 
    # The 'name' column in the WFS data contains IDs like '11000001'.
    # We map these to the official district names.
    
    district_mapping = {
        '11000001': 'Mitte',
        '11000002': 'Friedrichshain-Kreuzberg',
        '11000003': 'Pankow',
        '11000004': 'Charlottenburg-Wilmersdorf',
        '11000005': 'Spandau',
        '11000006': 'Steglitz-Zehlendorf',
        '11000007': 'Tempelhof-Schöneberg',
        '11000008': 'Neukölln',
        '11000009': 'Treptow-Köpenick',
        '11000010': 'Marzahn-Hellersdorf',
        '11000011': 'Lichtenberg',
        '11000012': 'Reinickendorf'
    }
    
    if 'name' in gdf.columns:
        # Check if values match our mapping keys (IDs)
        sample_val = str(gdf['name'].iloc[0])
        if sample_val in district_mapping:
            print("Mapping district IDs to names...")
            gdf['name'] = gdf['name'].astype(str).map(district_mapping)
    
    # Ensure we have 'name' and 'geometry'
    target_cols = ['name', 'geometry']
    available_cols = [c for c in target_cols if c in gdf.columns]
    
    gdf_mapped = gdf[available_cols].copy()
    
    print("Loading data into PostGIS table 'districts'...")
    try:
        gdf_mapped.to_postgis('districts', engine, if_exists='replace', index=False, 
                              dtype={'geometry': Geometry('POLYGON', srid=25833)}) # Or MULTIPOLYGON
        print("Data loaded successfully!")
    except Exception as e:
        print(f"Error loading data: {e}")

if __name__ == "__main__":
    # load_trees_to_postgis() # Already done
    load_districts_to_postgis()
