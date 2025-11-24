import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import folium
import os

# Database connection
DB_USER = "berlin_user"
DB_PASSWORD = "berlin_password"
DB_HOST = "localhost"
DB_PORT = "5433"
DB_NAME = "berlin_green_spaces"

OUTPUT_DIR = "analysis/output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def run_analysis():
    print("Connecting to database...")
    db_url = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(db_url)

    # 1. Calculate Green Space Density (Trees per sq km)
    print("Calculating Tree Density per District...")
    density_query = """
    SELECT 
        d.name AS district_name,
        COUNT(t.gml_id) AS tree_count,
        ST_Area(d.geometry) / 1000000 AS area_sq_km,
        COUNT(t.gml_id) / (ST_Area(d.geometry) / 1000000) AS trees_per_sq_km,
        d.geometry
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
    """
    
    gdf_density = gpd.read_postgis(density_query, engine, geom_col='geometry')
    
    print("\nTop 5 Districts by Tree Density:")
    print(gdf_density[['district_name', 'tree_count', 'trees_per_sq_km']].head())

    # 2. Static Map (Matplotlib)
    print("\nGenerating Static Density Map...")
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    gdf_density.plot(column='trees_per_sq_km', ax=ax, legend=True,
                     legend_kwds={'label': "Trees per sq km", 'orientation': "horizontal"},
                     cmap='Greens', edgecolor='black')
    
    for x, y, label in zip(gdf_density.geometry.centroid.x, gdf_density.geometry.centroid.y, gdf_density.district_name):
        ax.text(x, y, label, fontsize=8, ha='center')
        
    plt.title('Berlin Tree Density by District (Trees/km²)')
    plt.axis('off')
    static_map_path = os.path.join(OUTPUT_DIR, 'tree_density_map.png')
    plt.savefig(static_map_path, dpi=300, bbox_inches='tight')
    print(f"Saved static map to {static_map_path}")

    # 3. Interactive Map (Folium)
    print("\nGenerating Interactive Map...")
    # Reproject to WGS84 for Folium
    gdf_wgs84 = gdf_density.to_crs(epsg=4326)
    
    m = folium.Map(location=[52.52, 13.40], zoom_start=10, tiles='CartoDB positron')
    
    folium.Choropleth(
        geo_data=gdf_wgs84,
        name='choropleth',
        data=gdf_density,
        columns=['district_name', 'trees_per_sq_km'],
        key_on='feature.properties.district_name',
        fill_color='YlGn',
        fill_opacity=0.7,
        line_opacity=0.2,
        legend_name='Trees per sq km'
    ).add_to(m)
    
    # Add tooltips
    folium.GeoJson(
        gdf_wgs84,
        style_function=lambda feature: {
            'fillColor': '#ffffff',
            'color': 'black',
            'weight': 0.5,
            'dashArray': '5, 5'
        },
        tooltip=folium.GeoJsonTooltip(
            fields=['district_name', 'tree_count', 'trees_per_sq_km'],
            aliases=['District', 'Tree Count', 'Density (Trees/km²)'],
            localize=True
        )
    ).add_to(m)

    interactive_map_path = os.path.join(OUTPUT_DIR, 'tree_density_interactive.html')
    m.save(interactive_map_path)
    print(f"Saved interactive map to {interactive_map_path}")

if __name__ == "__main__":
    run_analysis()
