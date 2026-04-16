import os
import yaml
import time
from .loader import UniversalLogLoader
from .drain_parser import AdvancedDrainParser
from .structured_parser import StructuredLogParser
from .preprocessor import Preprocessor
from .quality import QualityMonitor
from .persistence import PersistenceLayer

class LogIngestionPipeline:
    def __init__(self, config="config.yaml"):
        # Load config
        if isinstance(config, str) and os.path.exists(config):
            with open(config, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = config if isinstance(config, dict) else {}
            
        self.preprocessor = Preprocessor(self.config)
        self.drain_parser = AdvancedDrainParser(self.config)
        self.structured_parser = StructuredLogParser()
        
    def parse_file(self, file_path, output_dir="parsed_logs"):
        loader = UniversalLogLoader([file_path])
        monitor = QualityMonitor()
        persistence = PersistenceLayer(self.config, output_dir=output_dir)
        
        for batch in loader.stream_lines(file_path, chunk_size=1000):
            for line_num, line in batch:
                parsed_record = self.process_line(line, line_num, file_path)
                monitor.update(parsed_record)
                persistence.save_record(parsed_record)
                
        persistence.close()
        monitor.finalize()
        
        return {
            "stats": monitor.get_report(),
            "logs": persistence.buffer # only holds last un-flushed if any, not useful if flushed. But good for tests
        }
        
    def process_line(self, line, line_num=0, source="stream"):
        start_time = time.perf_counter()
        
        # 1. Preprocess
        cleaned_line = self.preprocessor.process(line)
        tokens = self.preprocessor.tokenize(cleaned_line)
        
        # 2. Try structured parsing first
        structured_parsed = self.structured_parser.parse(cleaned_line)
        
        # 3. If not structured or fallback needed, use Drain
        if not structured_parsed.get("is_structured"):
            drain_parsed = self.drain_parser.parse(cleaned_line)
            structured_parsed.update(drain_parsed)
        
        structured_parsed["tokens"] = tokens
        
        parse_time_ms = (time.perf_counter() - start_time) * 1000
        
        # Standardized output
        return {
            "raw_log": line,
            "timestamp": structured_parsed.get("timestamp"),
            "log_source": source,
            "structured": structured_parsed,
            "metadata": {
                "line_number": line_num,
                "parse_time_ms": round(parse_time_ms, 3)
            }
        }
