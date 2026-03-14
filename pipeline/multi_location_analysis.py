import ee
import sqlite3
import json
from datetime import datetime

ee.Initialize(project='shorelineai-489919')

# Ghana coastal locations with metadata
locations = {
    'Ada Foah':  {'bounds': [0.55, 5.77, 0.75, 5.87],  'region': 'Greater Accra'},
    'Keta':      {'bounds': [0.95, 5.75, 1.05, 5.82],  'region': 'Volta Region'},
    'Anloga':    {'bounds': [0.88, 5.77, 0.98, 5.83],  'region': 'Volta Region'},
    'Winneba':   {'bounds': [-0.65, 5.32, -0.45, 5.42],'region': 'Central Region'},
    'Elmina':    {'bounds': [-1.45, 5.05, -1.25, 5.15],'region': 'Central Region'},
    'Anomabo':   {'bounds': [-1.15, 5.10, -0.95, 5.20],'region': 'Central Region'},
    'Dixcove':   {'bounds': [-1.98, 4.98, -1.78, 5.08],'region': 'Western Region'},
    'Axim':      {'bounds': [-2.25, 4.85, -2.05, 4.95],'region': 'Western Region'},
}

def get_water_area(bounds, start_date, end_date):
    aoi = ee.Geometry.Rectangle(bounds)
    ndwi = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        .median()
        .normalizedDifference(['B3', 'B8'])
        .rename('NDWI'))
    
    water_mask = ndwi.gt(0)
    area = water_mask.multiply(ee.Image.pixelArea()).reduceRegion(
        reducer=ee.Reducer.sum(),
        geometry=aoi,
        scale=10,
        maxPixels=1e8
    )
    return ee.Number(area.get('NDWI')).divide(1e6).getInfo()

# Connect to database
conn = sqlite3.connect('shorelineai.db')
cursor = conn.cursor()

print("Running analysis across all 8 Ghana coastal locations...\n")
print(f"{'Location':<12} {'2019 (km²)':<14} {'2024 (km²)':<14} {'Change (km²)':<14} {'Hectares'}")
print("-" * 65)

for name, meta in locations.items():
    # Skip Keta — already in database
    bounds = meta['bounds']
    region = meta['region']

    area_2019 = get_water_area(bounds, '2019-12-01', '2019-12-31')
    area_2024 = get_water_area(bounds, '2024-12-01', '2024-12-31')
    change = area_2024 - area_2019
    hectares = change * 100

    direction = "decreased" if change < 0 else "increased"
    abs_change = abs(change)

    # Auto-generate interpretation
    if change < -5:
        interp = f"Significant water area decrease of {abs_change:.2f} km² suggesting notable coastal or lagoon change."
    elif change < 0:
        interp = f"Moderate water area decrease of {abs_change:.2f} km² suggesting minor coastal change or seasonal variation."
    elif change > 5:
        interp = f"Significant water area increase of {abs_change:.2f} km² suggesting coastal erosion or lagoon expansion."
    else:
        interp = f"Minor water area change of {abs_change:.2f} km² suggesting relatively stable coastline."

    # Insert study area
    cursor.execute('''
        INSERT OR IGNORE INTO study_areas (name, region, country, aoi_bounds, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, region, 'Ghana', json.dumps(bounds), datetime.now().isoformat()))
    
    study_area_id = cursor.lastrowid or cursor.execute(
        'SELECT id FROM study_areas WHERE name = ?', (name,)).fetchone()[0]

    # Insert observations
    for year, area in [(2019, area_2019), (2024, area_2024)]:
        cursor.execute('''
            INSERT INTO shoreline_observations
            (study_area_id, year, month, water_area_km2, image_count, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (study_area_id, year, 'December', area, 0, 'Multi-location batch run', datetime.now().isoformat()))

    # Insert change record
    cursor.execute('''
        INSERT INTO change_records
        (study_area_id, year_start, year_end, water_area_start_km2,
         water_area_end_km2, change_km2, change_hectares, interpretation, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (study_area_id, 2019, 2024, area_2019, area_2024,
          change, hectares, interp, datetime.now().isoformat()))

    print(f"{name:<12} {area_2019:<14.4f} {area_2024:<14.4f} {change:<14.4f} {hectares:.2f}")

conn.commit()
conn.close()

print("\n✅ All locations processed and saved to shorelineai.db")