import time
import os
import psutil

class QualityMonitor:
    def __init__(self):
        self.metrics = {
            "total_lines": 0,
            "parsed_structured": 0,
            "parsed_unstructured": 0,
            "failed_lines": 0,
            "unique_templates": set(),
            "start_time": time.time(),
            "end_time": None
        }
        self.process = psutil.Process(os.getpid())

    def update(self, parsed_record):
        self.metrics["total_lines"] += 1
        
        if parsed_record.get("structured", {}).get("is_structured"):
            self.metrics["parsed_structured"] += 1
        elif "template_id" in parsed_record.get("structured", {}):
            self.metrics["parsed_unstructured"] += 1
            self.metrics["unique_templates"].add(parsed_record["structured"]["template_id"])
        else:
            self.metrics["failed_lines"] += 1
            
    def finalize(self):
        self.metrics["end_time"] = time.time()
        
    def get_report(self):
        duration = (self.metrics["end_time"] or time.time()) - self.metrics["start_time"]
        total = self.metrics["total_lines"]
        success_count = self.metrics["parsed_structured"] + self.metrics["parsed_unstructured"]
        
        mem_info = self.process.memory_info()
        mem_mb = mem_info.rss / (1024 * 1024)
        
        if mem_mb > 1024:
            print(f"WARNING: Memory usage exceeded 1GB ({mem_mb:.2f} MB)")
            
        return {
            "total_lines": total,
            "success_rate": round((success_count / total * 100) if total > 0 else 0, 2),
            "unique_templates": len(self.metrics["unique_templates"]),
            "template_explosion": len(self.metrics["unique_templates"]) > 10000,
            "time_seconds": round(duration, 3),
            "throughput_logs_per_sec": round(total / duration if duration > 0 else 0, 2),
            "memory_usage_mb": round(mem_mb, 2)
        }
