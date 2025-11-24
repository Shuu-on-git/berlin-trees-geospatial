import geopandas as gpd
import pandas as pd
import os

def fetch_trees_data(output_file="berlin_trees.gpkg", chunk_size=100000):
    """
    Fetches Berlin tree data from WFS and saves to GeoPackage.
    """
    wfs_url_base = "https://gdi.berlin.de/services/wfs/baumbestand?service=WFS&version=2.0.0&request=GetFeature&typeNames=baumbestand:strassenbaeume"
    
    print("Fetching data from Berlin Open Data WFS in chunks...")
    
    start_index = 0
    all_gdfs = []
    
    while True:
        print(f"Fetching chunk starting at index {start_index}...")
        try:
            url = f"{wfs_url_base}&count={chunk_size}&startIndex={start_index}"
            gdf_chunk = gpd.read_file(url, driver='WFS', ignore_geometry=False)
            
            if gdf_chunk.empty:
                print("No more data found.")
                break
                
            all_gdfs.append(gdf_chunk)
            rows_fetched = len(gdf_chunk)
            print(f"Fetched {rows_fetched} rows.")
            
            start_index += rows_fetched
            
        except Exception as e:
            print(f"Error fetching chunk at index {start_index}: {e}")
            break
    
    if all_gdfs:
        print("Concatenating chunks...")
        trees_gdf = pd.concat(all_gdfs, ignore_index=True)
        
        print(f"Total rows fetched: {len(trees_gdf)}")
        print(f"Saving data to {output_file}...")
        trees_gdf.to_file(output_file, driver='GPKG')
        print("Save complete!")
        return output_file
    else:
        print("Failed to fetch any data.")
        return None

def fetch_districts_data(output_file="berlin_districts.gpkg"):
    """
    Fetches Berlin district (Bezirk) data from WFS and saves to GeoPackage.
    """
    wfs_url = "https://gdi.berlin.de/services/wfs/alkis_bezirke?service=WFS&version=2.0.0&request=GetFeature&typeNames=alkis_bezirke:bezirksgrenzen"
    
    print(f"Fetching districts data from {wfs_url}...")
    try:
        gdf = gpd.read_file(wfs_url, driver='WFS')
        
        print(f"Fetched {len(gdf)} districts.")
        print(f"Saving data to {output_file}...")
        gdf.to_file(output_file, driver='GPKG')
        print("Save complete!")
        return output_file
    except Exception as e:
        print(f"Error fetching districts: {e}")
        return None

if __name__ == "__main__":
    # fetch_trees_data() # Already done
    fetch_districts_data()
