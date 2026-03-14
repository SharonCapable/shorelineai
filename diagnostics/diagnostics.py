import ee
import json

ee.Initialize(project='shorelineai-489919')

# Define 8 coastal locations across Ghana
locations = {
    'Keta (Volta)': [0.95, 5.75, 1.05, 5.82],
    'Ada/Songaw (Greater Accra)': [0.55, 5.75, 0.65, 5.85],
    'Tema (Greater Accra)': [-0.05, 5.60, 0.05, 5.70],
    'Accra (Greater Accra)': [-0.25, 5.50, -0.15, 5.60],
    'Winneba (Central)': [-0.65, 5.30, -0.55, 5.40],
    'Cape Coast (Central)': [-1.35, 5.05, -1.25, 5.15],
    'Sekondi-Takoradi (Western)': [-1.80, 4.85, -1.70, 4.95],
    'Axim (Western)': [-2.25, 4.80, -2.15, 4.95]
}

def check_availability(name, bounds, start_date, end_date):
    aoi = ee.Geometry.Rectangle(bounds)
    collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)))
    
    count = collection.size().getInfo()
    return count

print("Checking satellite data availability for Dec 2019 and Dec 2024...")
print("-" * 50)
print(f"{'Location':<30} | {'Dec 2019':<10} | {'Dec 2024':<10}")
print("-" * 50)

results = {}
for name, bounds in locations.items():
    count_2019 = check_availability(name, bounds, '2019-12-01', '2019-12-31')
    count_2024 = check_availability(name, bounds, '2024-12-01', '2024-12-31')
    print(f"{name:<30} | {count_2019:<10} | {count_2024:<10}")
    results[name] = {
        'count_2019': count_2019,
        'count_2024': count_2024,
        'bounds': bounds
    }

# Save results for next steps
with open('diagnostic_results.json', 'w') as f:
    json.dump(results, f, indent=4)

print("-" * 50)
print("Diagnostic complete. Results saved to diagnostic_results.json")