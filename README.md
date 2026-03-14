# ShorelineAI 🛰️
### Coastal Erosion Intelligence for West Africa using Satellite Data + QLoRA Fine-Tuning

---

## The Problem

West Africa's coastline is disappearing.

Communities in Keta, Ada Foah, and across Ghana's coast are being squeezed — the ocean advancing from one side, lagoons expanding from the other. Yet most coastal monitoring tools are either locked behind expensive commercial platforms, buried in academic papers, or simply don't exist for this region at the granularity communities and policymakers need.

ShorelineAI is a response to that gap. It combines free satellite imagery, geospatial analysis pipelines, and a domain fine-tuned language model to make coastal change data accessible, queryable, and explainable.

---

## Key Findings

Analysis of Sentinel-2 December composites (2019 vs 2024) across Ghana's coastline:

| Location | Region | Water Area 2019 | Water Area 2024 | Change | Risk |
|----------|--------|----------------|----------------|--------|------|
| Keta | Volta | 84.12 km² | 68.05 km² | -16.07 km² | 🔴 High |
| Ada Foah | Greater Accra | 32.97 km² | 21.17 km² | -11.79 km² | 🔴 High |
| Axim | Western | 5.70 km² | 3.89 km² | -1.82 km² | 🟡 Low |
| Dixcove | Western | 1.23 km² | 0.21 km² | -1.02 km² | 🟡 Low |
| Elmina | Central | 85.71 km² | 85.04 km² | -0.67 km² | 🟢 Stable |
| Anomabo | Central | 226.44 km² | 225.83 km² | -0.61 km² | 🟢 Stable |
| Winneba | Central | 120.00 km² | 119.79 km² | -0.21 km² | 🟢 Stable |
| Anloga | Volta | 50.78 km² | 50.86 km² | +0.08 km² | 🟢 Stable |

**Notable finding:** The Lake Songaw Lagoon area near Keta shows inland expansion between Goi and Kportitsekope — coastal communities are being squeezed from both the ocean and the lagoon simultaneously.

---

## System Architecture

```
Sentinel-2 Imagery (Google Earth Engine)
              ↓
NDWI Computation (Band 3 Green / Band 8 NIR)
              ↓
Multi-temporal Change Detection (2019 vs 2024)
              ↓
ETL Pipeline → SQLite Database (shorelineai.db)
              ↓
Dataset Formatter → 72 Prompt/Response Pairs (dataset.jsonl)
              ↓
QLoRA Fine-tuning → TinyLlama 1.1B (NVIDIA T4, GCP)
              ↓
Inference Pipeline → Coastal Intelligence Queries
```

---

## Technical Stack

**Geospatial & Remote Sensing**
- Google Earth Engine (Sentinel-2 S2_SR_HARMONIZED)
- NDWI water index computation
- Multi-temporal raster analysis
- `earthengine-api`, `geemap`, `geopandas`, `rasterio`

**Data Engineering**
- ETL pipeline with structured schema design
- SQLite database with relational tables (study_areas, observations, change_records)
- JSONL dataset formatting for instruction fine-tuning

**Machine Learning**
- Base model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
- Fine-tuning method: QLoRA (Quantized Low-Rank Adaptation)
- 4-bit NF4 quantization via BitsAndBytes
- LoRA rank: 16, alpha: 32, target modules: q_proj, v_proj
- Training: 5 epochs, loss 2.657 → 1.304, accuracy 49% → 71%
- Infrastructure: NVIDIA Tesla T4 (16GB VRAM), GCP europe-west4-a

---

## Limitations & Next Steps

**Current limitations:**
- 72 training examples produce domain fluency but occasional factual hallucination on specific numbers
- Analysis covers December composites only — seasonal variation not fully controlled
- AOI boundaries are approximate — lagoon water bodies influence area calculations

**ShorelineAI v2 — planned:**
- RAG layer on top of `shorelineai.db` for factual grounding
- Live GEE satellite queries via API for real-time inference
- Expanded dataset across more years (2015–2024) for trend analysis
- Additional West African coastal locations (Togo, Benin, Nigeria)

---

## Why This Matters

Ghana loses an estimated 1–2 metres of coastline per year in high-risk zones. The Keta Sea Defence was built at enormous cost after communities were already displaced. Early, accessible, data-driven monitoring could change that story — not just for Ghana, but for the entire West African coast.

ShorelineAI is a first step toward that.

---

## Author

**Sharon Iphy** — Geospatial Intelligence & AI Engineer  
[LinkedIn](https://linkedin.com/in/sharon-iphy) | [GitHub](https://github.com/SharonCapable)

*Built with Sentinel-2 satellite data, Google Earth Engine, and QLoRA fine-tuning on GPU cloud infrastructure.*