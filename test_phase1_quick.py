# test_phase1_quick.py
import os
import sys

# Add parent dir to path if running directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from phase1_log_ingestion import LogIngestionPipeline

def run_quick_test():
    if not os.path.exists("sample_logs/normal_app.log"):
        print("Required sample logs not found. Please run generate_sample_data.py first.")
        return

    pipeline = LogIngestionPipeline(config="phase1_log_ingestion/config.yaml")

    # Test with sample
    print("Parsing sample_logs/normal_app.log...")
    parsed = pipeline.parse_file("sample_logs/normal_app.log", output_dir="parsed_logs_quick")

    print("\n--- Results ---")
    print(f"✅ Parsed {parsed['stats']['total_lines']} logs")
    print(f"✅ Templates found: {parsed['stats']['unique_templates']}")
    print(f"✅ Parse rate: {parsed['stats']['success_rate']}%")
    print(f"✅ Time taken: {parsed['stats']['time_seconds']}s")

    # The pipeline buffers logs and flushes them to disk.
    # To verify schema, let's just parse a single line manually
    res = pipeline.process_line('2023-10-01 12:00:00 INFO User 123 logged in')
    
    assert "template_id" in res['structured']
    assert "parameters" in res['structured']
    print("✅ Schema validation passed")

if __name__ == "__main__":
    run_quick_test()
