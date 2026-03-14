import ee
import json

ee.Initialize(project='shorelineai-489919')

aoi = ee.Geometry.Rectangle([0.9, 5.7, 1.1, 5.9])

def get_ndwi(start_date, end_date):
    return (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        .median()
        .normalizedDifference(['B3', 'B8'])
        .rename('NDWI'))

# Extract shoreline as vector (where NDWI crosses 0 = water/land boundary)
def extract_shoreline(ndwi_image, label):
    water_mask = ndwi_image.gt(0)  # water = 1, land = 0
    shoreline = water_mask.reduceToVectors(
        geometry=aoi,
        scale=10,  # Sentinel-2 resolution
        geometryType='polygon',
        eightConnected=False,
        labelProperty='label',
        maxPixels=1e8
    )
    return shoreline

image_2019 = get_ndwi('2019-01-01', '2019-03-31')
image_2024 = get_ndwi('2024-01-01', '2024-03-31')

shoreline_2019 = extract_shoreline(image_2019, '2019')
shoreline_2024 = extract_shoreline(image_2024, '2024')

# Get feature counts as a proxy for shoreline complexity/change
count_2019 = shoreline_2019.size().getInfo()
count_2024 = shoreline_2024.size().getInfo()

print(f"Shoreline polygons 2019: {count_2019}")
print(f"Shoreline polygons 2024: {count_2024}")
print(f"Change in polygon count: {count_2024 - count_2019}")
print("✅ Shoreline vectors extracted")