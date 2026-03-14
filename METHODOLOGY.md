# Shoreline Analysis Methodology: Keta, Ghana

This document outlines the evolutionary thought process and technical methodology for assessing shoreline changes in Keta, Ghana, using Google Earth Engine (GEE) and Sentinel-2 satellite imagery.

## 1. Project Objective
The goal is to fine-tune a model/assessment framework to accurately detect:
- **Water Loss / Land Reclamation**: Areas where water has receded or land has been built up.
- **Water Gain / Land Loss**: Areas where coastal erosion or flooding has occurred.

## 2. Methodology Evolution

### Phase 1: Quarterly Assessment (Initial Attempt)
- **Timeframe**: First 3 months of each year (Q1).
- **Issue**: Detected an unusually large number of water pixels/polygons for 2024.
- **Hypothesis**: The results were skewed by inconsistent cloud cover or seasonal tidal variations that weren't properly filtered. It proved difficult to verify the validity of these large numbers.

### Phase 2: Seasonal Optimization (November)
- **Reasoning**: Shifted focus to the dry season (November) in Ghana to ensure:
    - Lower cloud cover (cleaner imagery).
    - Reduced tidal variability.
- **Obstacle**: Encountered a data gap—Green band (B3) data was unavailable for several key scenes in November 2024, preventing the calculation of NDWI.

### Phase 3: Successful Comparison (December)
- **Timeframe**: December 2019 vs. December 2024.
- **Reasoning**: December provided the most stable and complete data availability while maintaining the dry-season benefits.
- **Status**: Completed for Keta; expanding to 7 other coastal regions.

### Phase 4: Data Engineering (ETL)
- **Objective**: Transition from scattered scripts to a persistent knowledge base.
- **Implementation**: Created a SQLite database (`shorelineai.db`) to store study areas, raw observations, and calculated change records.
- **Significance**: This allows for multi-temporal tracking and cross-regional comparisons in a structured format ready for AI consumption.

### Phase 5: AI Dataset Synthesis (Fine-tuning Prep)
- **Objective**: Convert quantitative GEE data into a qualitative natural language dataset.
- **Implementation**: A dedicated formatter script generates multiple Instruction/Response pairs per database record (e.g., "What happened to the water area in Keta?").
- **Output**: A `dataset.jsonl` file containing hundreds of "synthetic expert" responses for LLM training (LoRA).

### Phase 6: Model Fine-tuning (Initial Results)
- **Status**: Initial fine-tuning of 72 domain-specific examples was successful.
- **Impact**: Successfully shifted model output toward **Coastal GIS reasoning**, improving its ability to contextualize change metrics.
- **Constraint**: Factual grounding remains limited by dataset size. For production-tier accuracy, the architecture must evolve to include either a much larger training set or **Retrieval-Augmented Generation (RAG)** to anchor responses to the `shorelineai.db` database.

## 3. Technical Implementation

### Data Pipeline
- **Google Earth Engine**: Parallel processing of Sentinel-2 MSI collection.
- **SQLite**: Local persistent storage for multi-region metadata.
- **JSONL**: Standardized format for LLM instruction tuning.

### Water Detection (NDWI)
The **Normalized Difference Water Index (NDWI)** is used to differentiate water bodies from land.
- **Formula**: `(Green - NIR) / (Green + NIR)` (In Sentinel-2: `(B3 - B8) / (B3 + B8)`)
- **Threshold**: `NDWI > 0` is classified as water.

## 4. Workflow Diagram

```mermaid
graph TD
    A[Start: Shoreline Assessment] --> B{Choose Timeframe}
    B -->|Iter 1: Q1| C[High Noise / Verification Issue]
    C --> D[Refine to Dry Season]
    B -->|Iter 2: Nov| E[Missing B3 Data 2024]
    E --> D
    D -->|Iter 3: Dec| F[Stable Data Found]
    
    subgraph GEE Extraction
    F --> G[Extract Sentinel-2 SR]
    G --> H[Cloud Filtering < 20%]
    H --> I[Median Reducer]
    I --> J[Calculate NDWI]
    end
    
    subgraph Data Engineering - ETL
    J --> K[Calculate Change km²/Hectars]
    K --> L[(SQLite DB: shorelineai.db)]
    L --> M[Multi-location Storage]
    end
    
    subgraph AI Training & Inference
    M --> N[Instruction Multiplier]
    N --> O[dataset.jsonl]
    O --> P[LoRA Fine-tuning]
    P --> Q[Result: Coastal GIS Reasoning]
    Q --> R{Factual Grounding?}
    R -->|No| S[Requires RAG / Larger Dataset]
    R -->|Yes| T[Queryable Coastal Insights Engine]
    end
```

## 5. Next Steps: Regional Expansion
To reach the required ~150-200 prompt/response pairs for high-quality LoRA fine-tuning, the analysis is being scaled to cover the entire Ghanaian coastline:
1.  **Ada/Songaw** (Greater Accra)
2.  **Tema** (Greater Accra)
3.  **Accra** (Greater Accra)
4.  **Winneba** (Central)
5.  **Cape Coast** (Central)
6.  **Sekondi-Takoradi** (Western)
7.  **Axim** (Western)

Each location will undergo the same December comparison, feeding the centralized database and expanding the training dataset.

## 6. Project Structure
Each stage of the methodology is reflected in the following scripts:
- **`etl_pipeline.py`**: Creates `shorelineai.db` and maps raw GEE metrics into relational tables.
- **`dataset_formatter.py`**: Converts DB records into a `dataset.jsonl` for fine-tuning.
- **`shoreline_area.py`**: Computes the quantitative area change used for ETL.
- **`interactive_map.py`**: Generates visual HTML verification maps.
- **`diagnostics.py`**: Used to verify satellite availability across the 8 coastal regions.
