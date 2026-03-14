import ee
ee.Initialize(project='shorelineai-489919')

# Ghana coastal locations
locations = {
    'Ada Foah':  [0.55, 5.77, 0.75, 5.87],
    'Keta':      [0.95, 5.75, 1.05, 5.82],
    'Anloga':    [0.88, 5.77, 0.98, 5.83],
    'Winneba':   [-0.65, 5.32, -0.45, 5.42],
    'Elmina':    [-1.45, 5.05, -1.25, 5.15],
    'Anomabo':   [-1.15, 5.10, -0.95, 5.20],
    'Dixcove':   [-1.98, 4.98, -1.78, 5.08],
    'Axim':      [-2.25, 4.85, -2.05, 4.95],
}

months = {
    'January':  ('01-01', '01-31'),
    'February': ('02-01', '02-28'),
    'November': ('11-01', '11-30'),
    'December': ('12-01', '12-31'),
}

years = [2019, 2024]

print(f"{'Location':<12} {'Year':<6} {'Jan':<5} {'Feb':<5} {'Nov':<5} {'Dec':<5}")
print("-" * 45)

for location, bounds in locations.items():
    aoi = ee.Geometry.Rectangle(bounds)
    for year in years:
        counts = []
        for month, (start, end) in months.items():
            try:
                count = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
                    .filterBounds(aoi)
                    .filterDate(f'{year}-{start}', f'{year}-{end}')
                    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
                    .size().getInfo())
                counts.append(str(count))
            except:
                counts.append('err')
        print(f"{location:<12} {year:<6} {counts[0]:<5} {counts[1]:<5} {counts[2]:<5} {counts[3]:<5}")
    print()