import numpy as np
from shapely.geometry import Point
import geopandas as gpd
import os

LAT_MIN, LAT_MAX = 8.20, 8.90
LON_MIN, LON_MAX = 76.50, 77.20
GRID_RESOLUTION = 0.015

MASK_PATH = "data/kerala_coastline.geojson"

def test_mask():
    if not os.path.exists(MASK_PATH):
        print(f"File not found: {MASK_PATH}")
        return
    
    mask_gdf = gpd.read_file(MASK_PATH)
    print("Mask GDF loaded.")
    print(mask_gdf)
    
    test_pt = Point(76.8, 8.5)
    print(f"Test point (76.8, 8.5) in mask? {mask_gdf.contains(test_pt).any()}")
    
    lat_points = np.arange(LAT_MIN, LAT_MAX, GRID_RESOLUTION)
    lon_points = np.arange(LON_MIN, LON_MAX, GRID_RESOLUTION)
    
    count = 0
    for lat in lat_points:
        for lon in lon_points:
            p = Point(round(float(lon), 5), round(float(lat), 5))
            if mask_gdf.contains(p).any():
                count += 1
    
    print(f"Total points in mask: {count}")
    print(f"Total points attempted: {len(lat_points) * len(lon_points)}")

if __name__ == "__main__":
    test_mask()
