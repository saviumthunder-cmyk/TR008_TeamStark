import json
import csv
import io
import re
from dateutil import parser as date_parser
from contextlib import suppress

class StructuredLogParser:
    def __init__(self):
        # Common keys for timestamps and log levels in json logs
        self.timestamp_keys = {'timestamp', 'time', '@timestamp', 'date', 'ts'}
        self.level_keys = {'level', 'log_level', 'severity', 'logLevel'}
        
        # Regex to find log level in raw string as fallback
        self.level_regex = re.compile(r'\b(INFO|WARN|WARNING|ERROR|FATAL|CRITICAL|DEBUG|TRACE)\b', re.IGNORECASE)

    def flatten_dict(self, d, parent_key='', sep='.'):
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self.flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)

    def extract_level_and_time(self, data_dict, raw_str=""):
        level = "INFO" # default
        timestamp = None
        
        # Search dictionary keys for level
        for k, v in data_dict.items():
            k_lower = k.lower()
            if k_lower in self.level_keys:
                level = str(v).upper()
                break
        else:
            # Fallback to regex on raw string
            match = self.level_regex.search(raw_str)
            if match:
                level = match.group(1).upper()

        # Search dictionary keys for timestamp
        for k, v in data_dict.items():
            if k.lower() in self.timestamp_keys:
                with suppress(Exception):
                    timestamp = date_parser.parse(str(v)).isoformat()
                break
                
        # If no timestamp found, we can optionally parse it from raw string, but we'll skip for now
        
        if level == "WARNING":
            level = "WARN"
            
        return level, timestamp

    def try_parse_json(self, line):
        try:
            data = json.loads(line)
            if isinstance(data, dict):
                flat_data = self.flatten_dict(data)
                level, ts = self.extract_level_and_time(flat_data, line)
                return {
                    "is_structured": True,
                    "format": "json",
                    "parameters": flat_data,
                    "log_level": level,
                    "timestamp": ts,
                    "raw_log": line
                }
        except json.JSONDecodeError:
            pass
        return None

    def try_parse_csv(self, line, delimiter=','):
        # Basic check if it looks like csv. Needs multiple delimiters and balanced quotes.
        # This is a naive attempt, mostly matching simple format
        if delimiter not in line:
            return None
            
        try:
            # Parse a single line of CSV
            reader = csv.reader(io.StringIO(line), delimiter=delimiter)
            row = next(reader)
            
            # If it just split into 1 column, it's not actually CSV
            if len(row) <= 1:
                return None
                
            # Create dummy column names
            data = {f"col_{i}": val for i, val in enumerate(row)}
            level, ts = self.extract_level_and_time(data, line)
            
            return {
                "is_structured": True,
                "format": "csv",
                "parameters": data,
                "log_level": level,
                "timestamp": ts,
                "raw_log": line
            }
        except Exception:
            pass
        return None

    def parse(self, line):
        # 1. Try JSON
        res = self.try_parse_json(line)
        if res:
            return res
            
        # 2. Try CSV/TSV
        res = self.try_parse_csv(line, ',')
        if res:
            return res
            
        res = self.try_parse_csv(line, '\t')
        if res:
            return res
            
        # 3. Try key=value pattern
        kv_pairs = re.findall(r'(\w+)=([^ ]+)', line)
        if kv_pairs and len(kv_pairs) > 2:
            data = {k: v for k, v in kv_pairs}
            level, ts = self.extract_level_and_time(data, line)
            return {
                "is_structured": True,
                "format": "kv",
                "parameters": data,
                "log_level": level,
                "timestamp": ts,
                "raw_log": line
            }

        # Not recognized as structured
        level, _ = self.extract_level_and_time({}, line)
        return {
            "is_structured": False,
            "log_level": level,
            "raw_log": line
        }
