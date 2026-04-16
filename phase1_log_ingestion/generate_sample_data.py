import os
import random
import json
from datetime import datetime, timedelta

def generate_sample_data(num_lines=10000):
    os.makedirs("sample_logs", exist_ok=True)
    
    start_time = datetime.now() - timedelta(days=1)
    
    # 1. normal_apache.log
    with open("sample_logs/normal_apache.log", "w") as f:
        for i in range(num_lines):
            ts = (start_time + timedelta(seconds=i)).strftime("%d/%b/%Y:%H:%M:%S +0000")
            ip = f"192.168.1.{random.randint(1, 255)}"
            status = random.choice([200, 200, 200, 200, 304, 404])
            f.write(f'{ip} - - [{ts}] "GET /api/v1/users HTTP/1.1" {status} {random.randint(500, 5000)}\n')

    # 2. normal_app.log
    with open("sample_logs/normal_app.log", "w") as f:
        for i in range(num_lines):
            ts = (start_time + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S,%f")[:-3]
            level = random.choice(["INFO", "INFO", "DEBUG", "WARN"])
            f.write(f"{ts} [{level}] [Thread-{random.randint(1, 10)}] com.example.App - User {random.randint(1000, 9999)} logged in successfully from IP 10.0.0.{random.randint(1, 255)}\n")

    # 3. anomaly_crash.log
    with open("sample_logs/anomaly_crash.log", "w") as f:
        for i in range(num_lines):
            ts = (start_time + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S")
            if i % 1000 == 0:
                f.write(f"{ts} FATAL OutOfMemoryError: Java heap space\n")
                f.write(f"\tat com.example.App.main(App.java:15)\n")
                f.write(f"\tat java.base/java.lang.Thread.run(Thread.java:829)\n")
            else:
                f.write(f"{ts} INFO Data processing completed for batch {i}\n")

    # 4. anomaly_timeout.log
    with open("sample_logs/anomaly_timeout.log", "w") as f:
        for i in range(num_lines):
            ts = (start_time + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S")
            if 4000 < i < 4100:
                f.write(f"{ts} ERROR Connection timeout waiting for Service DB at 10.1.2.3:5432 after 30000ms\n")
            else:
                f.write(f"{ts} INFO Query executed in {random.randint(10, 50)}ms\n")

    # 5. mixed_format.log
    with open("sample_logs/mixed_format.log", "w") as f:
        for i in range(num_lines):
            ts = (start_time + timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
            if i % 2 == 0:
                # JSON
                log = {"timestamp": ts, "level": "INFO", "message": f"Processed item {i}", "user_id": random.randint(1, 100)}
                f.write(json.dumps(log) + "\n")
            else:
                # syslog
                f.write(f"{ts} my-host my-app[{random.randint(100, 999)}]: INFO Item {i} processed successfully\n")
                
    print("Sample data generated in /sample_logs directory.")

if __name__ == "__main__":
    generate_sample_data()
