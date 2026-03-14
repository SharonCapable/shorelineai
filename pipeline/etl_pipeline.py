import sqlite3
import json
from datetime import datetime

# Create database
conn = sqlite3.connect('shorelineai.db')
cursor = conn.cursor()

# Create tables
cursor.executescript('''
    CREATE TABLE IF NOT EXISTS study_areas (
        id INTEGER PRIMARY KEY,
        name TEXT,
        region TEXT,
        country TEXT,
        aoi_bounds TEXT,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS shoreline_observations (
        id INTEGER PRIMARY KEY,
        study_area_id INTEGER,
        year INTEGER,
        month TEXT,
        water_area_km2 REAL,
        image_count INTEGER,
        notes TEXT,
        created_at TEXT,
        FOREIGN KEY (study_area_id) REFERENCES study_areas(id)
    );

    CREATE TABLE IF NOT EXISTS change_records (
        id INTEGER PRIMARY KEY,
        study_area_id INTEGER,
        year_start INTEGER,
        year_end INTEGER,
        water_area_start_km2 REAL,
        water_area_end_km2 REAL,
        change_km2 REAL,
        change_hectares REAL,
        interpretation TEXT,
        created_at TEXT,
        FOREIGN KEY (study_area_id) REFERENCES study_areas(id)
    );
''')

# Insert our Keta/Lake Songaw study area
cursor.execute('''
    INSERT INTO study_areas (name, region, country, aoi_bounds, created_at)
    VALUES (?, ?, ?, ?, ?)
''', (
    'Lake Songaw - Keta Coastal Zone',
    'Greater Accra / Volta Region',
    'Ghana',
    json.dumps([0.95, 5.75, 1.05, 5.82]),
    datetime.now().isoformat()
))

study_area_id = cursor.lastrowid

# Insert our observations
observations = [
    (study_area_id, 2019, 'December', 84.1227, 4, 'Baseline observation'),
    (study_area_id, 2024, 'December', 68.0500, 3, 'Comparison observation'),
]

cursor.executemany('''
    INSERT INTO shoreline_observations 
    (study_area_id, year, month, water_area_km2, image_count, notes, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', [obs + (datetime.now().isoformat(),) for obs in observations])

# Insert change record
change_km2 = 68.0500 - 84.1227
cursor.execute('''
    INSERT INTO change_records
    (study_area_id, year_start, year_end, water_area_start_km2, 
     water_area_end_km2, change_km2, change_hectares, interpretation, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
''', (
    study_area_id, 2019, 2024, 84.1227, 68.0500,
    change_km2, change_km2 * 100,
    'Water area decreased by 16.07 km² (1607 hectares). Likely driven by lagoon contraction and seasonal variation. Red patch near Lake Songaw Lagoon suggests inland lagoon expansion between Goi and Kportitsekope, squeezing coastal communities from both sea and lagoon sides.',
    datetime.now().isoformat()
))

conn.commit()

# Verify
print("=== DATABASE LOADED ===")
print(f"Study areas: {cursor.execute('SELECT COUNT(*) FROM study_areas').fetchone()[0]}")
print(f"Observations: {cursor.execute('SELECT COUNT(*) FROM shoreline_observations').fetchone()[0]}")
print(f"Change records: {cursor.execute('SELECT COUNT(*) FROM change_records').fetchone()[0]}")

conn.close()
print("✅ ETL pipeline complete — shorelineai.db created")