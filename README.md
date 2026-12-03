# Spotify Data Pipeline

A reproducible data engineering portfolio demonstration of incremental music catalog ingestion, data quality checks, deduplication, warehouse modeling and analytics.

> This is a reconstructed demo using synthetic Spotify-style records. It is not the original resume project, does not access Spotify live, and does not claim a deployed AWS/Snowflake/Power BI environment.

## Architecture
```mermaid
flowchart LR
 A[Synthetic API batches] --> B[Raw JSON / S3 landing design]
 B --> C[Validation and quarantine]
 C --> D[Incremental upsert / SQLite]
 D --> E[SQL analytics]
 E --> F[Streamlit dashboard]
```

## Local quickstart
```bash
python -m pip install -r requirements.txt
python run.py
python -m unittest test_demo
streamlit run app.py
```
The pipeline writes raw JSON, quarantine CSV, an SQLite warehouse, an analytics CSV and a chart. Running again upserts by track ID and update timestamp rather than creating duplicates.

## Data model
| Field | Meaning |
|---|---|
| track_id | Unique track key |
| artist | Synthetic artist label |
| genre | Music category |
| popularity | Synthetic popularity score (0–100) |
| updated_at | UTC source update timestamp |

## Cloud migration design
Map raw JSON to partitioned S3 bronze storage, validate and transform with Glue/PySpark into curated Parquet, stage files in Snowflake, MERGE on track ID with a timestamp guard, and connect Power BI to aggregated warehouse views. See sql/snowflake_merge.sql for a reference warehouse merge. Cloud credentials and live deployment are not included.

## Quality and evaluation
Tests cover duplicate prevention, stale update handling and quarantine of invalid records. Dashboard KPIs and charts are calculated from synthetic output, not Spotify listening statistics.

## Preview
Run the pipeline to generate assets/genre-preview.png, then launch Streamlit for the interactive dashboard.


## Verification and dashboard
[![CI](https://github.com/mansibhosle/spotify-data-pipeline/actions/workflows/demo.yml/badge.svg)](https://github.com/mansibhosle/spotify-data-pipeline/actions/workflows/demo.yml)

The Streamlit app initializes synthetic outputs on first launch. For a clean local run, use `python run.py` and `python -m unittest test_demo`. Generated outputs are demonstration results, not original project evidence.
