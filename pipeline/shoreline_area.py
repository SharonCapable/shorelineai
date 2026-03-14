import ee
ee.Initialize(project='shorelineai-489919')

# Tighter strip - just the ocean-facing coast, excludes Keta Lagoon
aoi = ee.Geometry.Rectangle([0.95, 5.75, 1.05, 5.82])

def get_water_area(start_date, end_date, label):
    ndwi = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        .median()
        .normalizedDifference(['B3', 'B8'])
        .rename('NDWI'))
    
    water_mask = ndwi.gt(0)
    
    # Calculate water area in square kilometers
    area = water_mask.multiply(ee.Image.pixelArea()).reduceRegion(
        reducer=ee.Reducer.sum(),
        geometry=aoi,
        scale=10,
        maxPixels=1e8
    )
    
    area_km2 = ee.Number(area.get('NDWI')).divide(1e6).getInfo()
    print(f"{label} water area: {area_km2:.4f} km²")
    return area_km2

# Same month, different years - eliminates seasonal bias
area_2019 = get_water_area('2019-12-01', '2019-12-31', '2019')
area_2024 = get_water_area('2024-12-01', '2024-12-31', '2024')

diff = area_2024 - area_2019
direction = "gained" if diff < 0 else "lost"

print(f"\n📊 Land {direction}: {abs(diff):.4f} km² over 5 years")
print(f"That's approximately {abs(diff) * 100:.2f} hectares")