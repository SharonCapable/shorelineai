import sqlite3
import json

conn = sqlite3.connect('shorelineai.db')
cursor = conn.cursor()

cursor.execute('''
    SELECT 
        sa.name, sa.region, sa.country,
        cr.year_start, cr.year_end,
        cr.water_area_start_km2, cr.water_area_end_km2,
        cr.change_km2, cr.change_hectares,
        cr.interpretation
    FROM change_records cr
    JOIN study_areas sa ON cr.study_area_id = sa.id
''')

records = cursor.fetchall()
conn.close()

dataset = []

for r in records:
    name, region, country, y1, y2, w1, w2, change, hectares, interpretation = r

    direction = "decreased" if change < 0 else "increased"
    abs_change = abs(change)
    abs_hectares = abs(hectares)
    years_apart = y2 - y1

    # Determine significance
    if abs_change > 10:
        significance = "significant"
        risk = "high"
    elif abs_change > 2:
        significance = "moderate"
        risk = "medium"
    else:
        significance = "minor"
        risk = "low"

    pairs = [
        # Basic change question
        {
            "prompt": f"What happened to the water area in {name} between {y1} and {y2}?",
            "response": f"Sentinel-2 satellite analysis of {name} ({region}, {country}) shows water area {direction} from {w1:.2f} km² in December {y1} to {w2:.2f} km² in December {y2}, a {significance} change of {abs_change:.2f} km² ({abs_hectares:.0f} hectares) over {years_apart} years. {interpretation}"
        },
        # Hectares question
        {
            "prompt": f"How many hectares of coastal change were detected at {name}?",
            "response": f"Multi-temporal NDWI analysis of {name} detected a water area shift of {abs_hectares:.0f} hectares ({abs_change:.2f} km²) between December {y1} and December {y2}. This is considered a {significance} change. {interpretation}"
        },
        # Risk assessment question
        {
            "prompt": f"What is the coastal change risk level at {name}?",
            "response": f"Based on Sentinel-2 change detection, {name} in {region}, {country} shows a {risk} risk level. Water area {direction} by {abs_change:.2f} km² ({abs_hectares:.0f} hectares) between {y1} and {y2}. {interpretation}"
        },
        # Methodology question
        {
            "prompt": f"What methodology was used to assess coastal change at {name}?",
            "response": f"Coastal change at {name} was assessed using multi-temporal Sentinel-2 satellite imagery (10m resolution) for December {y1} and December {y2}. NDWI (Normalized Difference Water Index) was computed using Green and NIR bands to extract water extent. Area calculation used pixel-level summation at 10m scale via Google Earth Engine. Results show a {significance} water area change of {abs_change:.2f} km²."
        },
        # Comparison to other locations
        {
            "prompt": f"How does coastal change at {name} compare to other Ghana coastal zones?",
            "response": f"{name} shows a {significance} water area change of {abs_change:.2f} km² ({abs_hectares:.0f} hectares) between {y1} and {y2}, indicating {risk} coastal dynamics. Across Ghana's coastline, change hotspots include Ada Foah (-11.79 km²) and Keta (-16.07 km²), while locations like Winneba and Anomabo remain relatively stable. {name} falls in the {risk} change category."
        },
        # Plain language summary
        {
            "prompt": f"Explain the coastal situation at {name} in simple terms.",
            "response": f"{name} on Ghana's coast was monitored using satellite imagery between {y1} and {y2}. The analysis shows {significance} change — water area {direction} by about {abs_change:.2f} km², equivalent to roughly {abs_hectares:.0f} football pitches. This suggests {interpretation.lower()}"
        },
        # Policy/action question
        {
            "prompt": f"What actions would you recommend based on coastal data for {name}?",
            "response": f"Based on {significance} coastal change detected at {name} ({abs_change:.2f} km² over {years_apart} years), the following is recommended: {'Immediate monitoring and intervention — erosion hotspot requiring coastal protection measures such as sea defence structures, mangrove restoration, and community early warning systems.' if risk == 'high' else 'Continued monitoring with annual satellite reassessment. Current change levels suggest natural variation but trends should be tracked.' if risk == 'medium' else 'Routine monitoring sufficient. Coastline appears stable with minor variation likely attributable to seasonal factors.'}"
        },
        # GEE technical question
        {
            "prompt": f"What satellite data was used for the {name} coastal analysis?",
            "response": f"The {name} analysis used Copernicus Sentinel-2 Surface Reflectance (S2_SR_HARMONIZED) imagery accessed via Google Earth Engine. December composites were generated for {y1} and {y2} using median pixel values from scenes with less than 20% cloud cover. NDWI was computed from Band 3 (Green) and Band 8 (NIR) at 10m spatial resolution across the {region} coastal study area."
        },
    ]

    dataset.extend(pairs)

# Save as JSONL
with open('dataset.jsonl', 'w') as f:
    for item in dataset:
        f.write(json.dumps(item) + '\n')

print(f"✅ Dataset created: {len(dataset)} prompt/response pairs from {len(records)} locations")
print("Saved to dataset.jsonl\n")

# Preview
print("=== SAMPLE PAIRS ===")
for i, item in enumerate(dataset[:3]):
    print(f"\n--- Pair {i+1} ---")
    print(f"PROMPT: {item['prompt']}")
    print(f"RESPONSE: {item['response'][:150]}...")