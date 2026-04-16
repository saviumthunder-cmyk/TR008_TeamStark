import os
import sqlite3
import json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

class PersistenceLayer:
    def __init__(self, config, output_dir="parsed_logs"):
        self.config = config.get("output", {})
        self.format = self.config.get("format", "parquet")
        self.compression = self.config.get("compression", "snappy")
        self.output_dir = output_dir
        self.batch_size = self.config.get("batch_size", 10000)
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.buffer = []
        self.file_counter = 0

        if self.format == "sqlite":
            self.db_path = os.path.join(self.output_dir, "logs.db")
            self._init_sqlite()

    def _init_sqlite(self):
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS parsed_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                log_source TEXT,
                log_level TEXT,
                template_id TEXT,
                template_pattern TEXT,
                parameters TEXT,
                tokens TEXT,
                raw_log TEXT,
                metadata TEXT
            )
        ''')
        self.conn.commit()

    def save_record(self, record):
        self.buffer.append(record)
        if len(self.buffer) >= self.batch_size:
            self.flush()

    def flush(self):
        if not self.buffer:
            return

        if self.format == "parquet":
            self._flush_parquet()
        elif self.format == "sqlite":
            self._flush_sqlite()
        elif self.format == "jsonl":
            self._flush_jsonl()
            
        self.buffer = []

    def _prepare_flat_dicts(self):
        records = []
        for r in self.buffer:
            structured = r.get("structured", {})
            metadata = r.get("metadata", {})
            
            flat = {
                "timestamp": r.get("timestamp", ""),
                "log_source": r.get("log_source", ""),
                "log_level": structured.get("log_level", ""),
                "template_id": structured.get("template_id", ""),
                "template_pattern": structured.get("template_pattern", ""),
                "parameters": json.dumps(structured.get("parameters", {})),
                "tokens": json.dumps(structured.get("tokens", [])),
                "raw_log": r.get("raw_log", ""),
                "metadata": json.dumps(metadata)
            }
            records.append(flat)
        return records

    def _flush_parquet(self):
        records = self._prepare_flat_dicts()
        df = pd.DataFrame(records)
        table = pa.Table.from_pandas(df)
        
        file_path = os.path.join(self.output_dir, f"part_{self.file_counter:04d}.parquet")
        pq.write_table(table, file_path, compression=self.compression)
        self.file_counter += 1

    def _flush_sqlite(self):
        records = self._prepare_flat_dicts()
        tuples = [
            (
                r["timestamp"], r["log_source"], r["log_level"], 
                r["template_id"], r["template_pattern"], r["parameters"], 
                r["tokens"], r["raw_log"], r["metadata"]
            )
            for r in records
        ]
        
        self.cursor.executemany('''
            INSERT INTO parsed_logs 
            (timestamp, log_source, log_level, template_id, template_pattern, parameters, tokens, raw_log, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', tuples)
        self.conn.commit()

    def _flush_jsonl(self):
        file_path = os.path.join(self.output_dir, f"part_{self.file_counter:04d}.jsonl")
        with open(file_path, 'w', encoding='utf-8') as f:
            for r in self.buffer:
                f.write(json.dumps(r) + '\n')
        self.file_counter += 1

    def close(self):
        self.flush()
        if self.format == "sqlite" and hasattr(self, 'conn'):
            self.conn.close()
