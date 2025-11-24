# Berlin Trees Geospatial Analysis 🌳

A geospatial analysis pipeline for Berlin's urban green spaces. This project ingests data on over 430,000 trees and district boundaries, stores them in a PostGIS database, and calculates tree density per district.

## 🚀 Features
-   **ETL Pipeline**: Robust Python scripts to fetch data from Berlin Open Data WFS (handling pagination) and load it into PostGIS.
-   **Spatial Database**: Dockerized PostgreSQL/PostGIS setup for managing geospatial data.
-   **Analysis**: SQL and Python-based spatial analysis to calculate tree density (trees/km²).
-   **Visualization**: Generates static (`.png`) and interactive (`.html`) maps.

## 🛠️ Setup

### Prerequisites
-   Docker & Docker Compose
-   Python 3.11+

### 1. Database Setup
Start the PostGIS database container:
```bash
docker-compose up -d
```
The database will be available on port **5433** (mapped to avoid conflicts with local Postgres).

### 2. Python Environment
Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt  # (Create this if needed, or install manually)
# Dependencies: geopandas pandas sqlalchemy geoalchemy2 psycopg2-binary matplotlib folium mapclassify
```

## 🔄 Running the Pipeline

### 1. Extract Data
Fetch trees and district boundaries from WFS:
```bash
python etl/extract.py
```
*Creates `berlin_trees.gpkg` and `berlin_districts.gpkg`.*

### 2. Load Data
Load the GeoPackages into PostGIS:
```bash
python etl/load.py
```
*Populates `trees` and `districts` tables.*

### 3. Run Analysis
Perform spatial analysis and generate maps:
```bash
python analysis/run_analysis.py
```
*Outputs results to `analysis/output/`.*

## 📊 Results
Check the `analysis/output/` directory for:
-   `tree_density_map.png`: Static map of tree density.
-   `tree_density_interactive.html`: Interactive map to explore data.

## 🛑 Cleanup
Stop the database container:
```bash
docker-compose down
```
