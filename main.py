import geopandas as gpd
import pandas as pd

# WFS URL base
wfs_url_base = "https://gdi.berlin.de/services/wfs/baumbestand?service=WFS&version=2.0.0&request=GetFeature&typeNames=baumbestand:strassenbaeume"

print("Fetching data from Berlin Open Data WFS in chunks...")

chunk_size = 100000
start_index = 0
all_gdfs = []

while True:
    print(f"Fetching chunk starting at index {start_index}...")
    try:
        # Construct URL with pagination
        url = f"{wfs_url_base}&count={chunk_size}&startIndex={start_index}"
        gdf_chunk = gpd.read_file(url, driver='WFS', ignore_geometry=False)
        
        if gdf_chunk.empty:
            print("No more data found.")
            break
            
        all_gdfs.append(gdf_chunk)
        rows_fetched = len(gdf_chunk)
        print(f"Fetched {rows_fetched} rows.")
        
        start_index += rows_fetched
        
        # If we fetched fewer rows than requested, and it's 0, we are done.
        # But since we check empty above, we just continue until empty.
        # Note: Some WFS servers return full page even if last page is partial? 
        # No, usually they return what they have.
        # If we want to be super safe, we just loop until empty.
        
    except Exception as e:
        print(f"Error fetching chunk at index {start_index}: {e}")
        break

if all_gdfs:
    print("Concatenating chunks...")
    trees_gdf = pd.concat(all_gdfs, ignore_index=True)
    
    # Check the data
    print("Data fetched successfully!")
    print(f"Total rows fetched: {len(trees_gdf)}")
    print(f"CRS: {trees_gdf.crs}")
    
    # Basic Tests
    assert not trees_gdf.empty, "GeoDataFrame is empty!"
    assert trees_gdf.crs is not None, "CRS is missing!"
    assert 'geometry' in trees_gdf.columns, "Geometry column missing!"
    
    print("\nSUCCESS: All basic tests passed (Data is not empty, has CRS, has geometry).")
    print(trees_gdf.head())
    
    # Save to GeoPackage
    output_file = "berlin_trees.gpkg"
    print(f"\nSaving data to {output_file}...")
    trees_gdf.to_file(output_file, driver='GPKG')
    print("Save complete!")
else:
    print("Failed to fetch any data.")
    exit(1)
