import ee
ee.Initialize(project='shorelineai-489919')

# Define Ghana coastline study area (Keta - heavily eroded area)
aoi = ee.Geometry.Rectangle([0.9, 5.7, 1.1, 5.9])

# Pull Sentinel-2 imagery for two time periods
def get_sentinel_image(start_date, end_date):
    return (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        .median()
        .normalizedDifference(['B3', 'B8'])  # NDWI = Green - NIR
        .rename('NDWI'))

# Compare 2019 vs 2024
image_2019 = get_sentinel_image('2019-01-01', '2019-03-31')
image_2024 = get_sentinel_image('2024-01-01', '2024-03-31')

# Print basic info to confirm data is coming through
print("2019 image info:", image_2019.getInfo()['type'])
print("2024 image info:", image_2024.getInfo()['type'])
print("Study area (Keta, Ghana):", aoi.getInfo()['type'])
print("Shoreline extraction ready ✅")