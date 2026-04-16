import os
import sys
import glob

# Add parent dir to path if running directly
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from phase1_log_ingestion import LogIngestionPipeline
from phase1_log_ingestion.generate_sample_data import generate_sample_data

def run_demo():
    print("=== Phase 1: Log Ingestion & Parsing Demo ===")
    
    # 1. Generate sample data if not exists
    if not os.path.exists("sample_logs") or len(glob.glob("sample_logs/*.log")) < 5:
        print("Generating sample data...")
        generate_sample_data(20000) # Total 100K logs (5 files * 20K)
        
    pipeline = LogIngestionPipeline("phase1_log_ingestion/config.yaml")
    
    log_files = glob.glob("sample_logs/*.log")
    
    print("\nStarting parsing pipeline for 5 files...")
    total_stats = {
        "total_lines": 0,
        "success_rate": 0,
        "time_seconds": 0
    }
    
    for file_path in log_files:
        print(f"\nProcessing {file_path}...")
        parsed = pipeline.parse_file(file_path, output_dir="parsed_demo_output")
        stats = parsed["stats"]
        print(f"Stats: {stats['total_lines']} lines parsed in {stats['time_seconds']}s")
        print(f"Templates found: {stats['unique_templates']}")
        print(f"Memory Usage: {stats['memory_usage_mb']} MB")
        
        total_stats["total_lines"] += stats["total_lines"]
        total_stats["time_seconds"] += stats["time_seconds"]
        
    print("\n=== Final Report ===")
    print(f"Total Logs Parsed: {total_stats['total_lines']}")
    print(f"Total Time Taken : {round(total_stats['time_seconds'], 3)} seconds")
    print(f"Overall Throughput: {round(total_stats['total_lines'] / total_stats['time_seconds'] if total_stats['time_seconds'] > 0 else 0, 2)} logs/sec")
    print("Output saved to 'parsed_demo_output' directory in Parquet format.")

if __name__ == "__main__":
    run_demo()
