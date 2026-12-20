# Scalable Data Pipeline

A simple, runnable base project for a scalable ETL pipeline in pure Python
(standard library only).

## How it scales
- **Streaming extract**: CSVs are read in fixed-size chunks, so memory stays flat regardless of file size.
- **Parallel transform**: chunks are validated/cleaned in a `ProcessPoolExecutor` (configurable `workers`).
- **Safe load**: a single writer performs batched, idempotent upserts into SQLite (re-runs never duplicate rows).
- **Resilience**: load step retries with exponential backoff; bad rows are counted and rejected, not fatal.

## Structure
```
main.py                  CLI entry point
config.json              settings (paths, chunk size, workers, retries)
generate_sample_data.py  creates sample CSVs
pipeline/
  config.py extract.py transform.py load.py runner.py
tests/test_pipeline.py
```

## Run
```bash
python generate_sample_data.py 20000 3     # optional: 3 files x 20k rows
python main.py                             # or: python main.py --workers 8
pytest                                     # run tests
```
Output goes to `data/output/warehouse.db` (table `transactions`).

## Extending
- Swap SQLite in `load.py` for Postgres/Snowflake/BigQuery.
- Replace `extract.py` with S3, Kafka or API sources.
- Orchestrate `main.py` with Airflow, Prefect or cron.
