# Phase 1: Intelligent Log Anomaly Detection System - Data Ingestion & Parsing

This package provides a robust, scalable, and production-ready log ingestion and parsing pipeline using a mix of structure auto-detection, CSV/JSON parsing, and advanced Drain (drain3) fallback for unstructured logs. Output is serialized into Parquet files for Phase 2 consumption.

## Features Added

* **Auto-format detection:** Dynamically tries JSON, CSV, key=value, and then falls back to Drain pattern extraction.
* **Large File Streaming:** Uses Generators via `UniversalLogLoader` which yields batches, preventing memory overflow.
* **Performance Optimizations:** Pre-compiled regexes, fast dictionaries, PyArrow integration for output serialization.
* **Data Privacy:** PII masking (IPs, Emails, CCs) implemented in `Preprocessor`.
* **Universal Output:** Uniform schema compatible directly with Pandas/Phase 2 (contains `template_id`, `tokens`, etc.).

## Quick Start Guide

### 1. Install Requirements

```bash
pip install -r phase1_log_ingestion/requirements.txt
```

### 2. Generate Sample Data

```bash
python phase1_log_ingestion/generate_sample_data.py
```
This will create a `sample_logs` folder with 5 kinds of logs (Apache, App, Crash, Timeout, Mixed).

### 3. Quick Run

```bash
python test_phase1_quick.py
```

### 4. Full Demo

```bash
python demo_phase1.py
```
This parses all 5 sample files, outputs performance metrics, and serialization to `parsed_demo_output/`.

## Architecture Overview

1. `UniversalLogLoader` loads globs/files, checks encodings automatically, yields batches.
2. `QualityMonitor` records throughput and parsing outcomes.
3. Single line passes through `Preprocessor` for lowercasing, stop-character handling, and masking.
4. Parsing attempts structured paths (`StructuredLogParser`). If unsuccessful, delegates to `AdvancedDrainParser`.
5. Logs are flattened to standard Schema, batched in memory, and asynchronously flushed to formats (Parquet) via `PersistenceLayer`.
