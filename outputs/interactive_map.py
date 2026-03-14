import ee
import geemap

ee.Initialize(project='shorelineai-489919')

aoi = ee.Geometry.Rectangle([0.95, 5.75, 1.05, 5.82])

def get_water_mask(start_date, end_date):
    return (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        .median()
        .normalizedDifference(['B3', 'B8'])
        .rename('NDWI')
        .gt(0))

water_2019 = get_water_mask('2019-12-01', '2019-12-31')
water_2024 = get_water_mask('2024-12-01', '2024-12-31')

# Create change layer: 1=water in 2019 only, 2=water in 2024 only, 3=water in both
change = water_2019.multiply(1).add(water_2024.multiply(2))

Map = geemap.Map()
Map.centerObject(aoi, 13)
Map.addLayer(water_2019, {'palette': ['white', 'blue']}, '2019 Water')
Map.addLayer(water_2024, {'palette': ['white', 'red']}, '2024 Water')
Map.addLayer(change, {'min': 1, 'max': 3, 'palette': ['blue', 'red', 'purple']}, 'Change (blue=lost, red=gained, purple=stable water)')
Map.addLayerControl()
Map.save('shoreline_map.html')
print("Map saved as shoreline_map.html — open it in your browser")