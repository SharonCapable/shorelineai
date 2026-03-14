import ee

print("Initializing...")
ee.Initialize(project='shorelineai-489919')
print("Initialized OK")

aoi = ee.Geometry.Rectangle([0.95, 5.75, 1.05, 5.82])
print("AOI created")

try:
    collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate('2019-01-01', '2019-01-31')
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)))
    print("Collection built")
    
    count = collection.size().getInfo()
    print(f"Count: {count}")

except Exception as e:
    print(f"ERROR: {e}")