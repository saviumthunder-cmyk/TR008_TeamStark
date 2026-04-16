import asyncio
import json
import random
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import the actual ML Pipeline from the user's codebase
from main_system import LogAnomalyDetector

app = FastAPI(title="Nexus AI - Log Anomaly Live Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Initialize and Pre-train the ML Detector
print("Initializing ML LogAnomalyDetector...")
detector = LogAnomalyDetector()
normal_baseline_logs = [
    "2024-01-15 10:30:45 INFO [System] Server started successfully",
    "2024-01-15 10:31:12 INFO [Database] Connection pool initialized",
    "2024-01-15 10:33:30 INFO [Network] Normal traffic flow",
    "2024-01-15 10:38:15 INFO [API] Request processed successfully",
    "2024-01-15 10:35:10 INFO [System] Garbage collection triggered"
] * 10
# Train the IsolationForest to recognize the normal baseline
detector.train(normal_baseline_logs)

# 2. Define standard operation logs vs critical un-trained events
standard_logs = [
    "INFO [Auth] User login successful for admin",
    "INFO [Database] Query executed in 15ms",
    "INFO [Worker] Batch job 4001 completed successfully",
    "DEBUG [Router] Checking health endpoints",
    "WARNING [Memory] Heap usage is at 60%"
]

critical_scenarios = [
    "CRITICAL [Payment] Connection timeout after 30 seconds to Gateway API",
    "ERROR [Database] DEADLOCK EXCEPTION: TRANSACTION ROLLED BACK continuously",
    "FATAL [Network] Unknown packets dropped in Subnet VPC-EAST",
    "CRITICAL [Compute] CPU Thermal throttling detected on Node 7"
]

@app.websocket("/ws/log-stream")
async def websocket_stream(websocket: WebSocket):
    await websocket.accept()
    print("React Dashboard Connected to Python ML Engine.")
    iteration = 0
    
    try:
        while True:
            await asyncio.sleep(1.5)
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            iteration += 1

            # Determine whether to generate a normal log or crash the system
            if iteration % 15 == 0:
                raw_log = f"{now_str} {random.choice(critical_scenarios)}"
            else:
                raw_log = f"{now_str} {random.choice(standard_logs)}"

            # 3. Pass the generated raw log string into the actual Machine Learning Model
            anomalies_detected = detector.detect_anomalies([raw_log])
            
            # Format payload for the frontend
            parsed = detector.parse_log(raw_log)
            level = parsed.get("level", "INFO")
            color = "text-emerald-400" if level == "INFO" else "text-yellow-400" if level == "WARNING" else "text-red-500 font-bold"

            payload = {
                "type": level,
                "time": parsed.get("timestamp", datetime.now().strftime("%H:%M:%S")),
                "text": parsed.get("message", raw_log),
                "color": color,
                "isCrit": level in ["CRITICAL", "ERROR", "FATAL"],
                "is_anomaly": False
            }

            # If the ML model detected it as a genuine anomaly:
            if len(anomalies_detected) > 0:
                a = anomalies_detected[0]
                payload["is_anomaly"] = True
                
                # We map the Python ML reasoning to the React GUI structure
                payload["anomaly_data"] = {
                    "alertTitle": a["anomaly_type"],
                    "alertDesc": f"AI Confidence Score: {a['anomaly_score']}%. Severity inferred as {a['severity']}.",
                    "actionTitle": "Initiating Autonomous Healer Protocol",
                    "actionReason": a["healing_action"],
                    "actionColor": "red" if a["severity"] == "CRITICAL" else "orange"
                }
                print(f"[ML ANOMALY DETECTED] {a['anomaly_type']} (Score: {a['anomaly_score']}) -> Action: {a['healing_action']}")

            await websocket.send_text(json.dumps(payload))
            
    except WebSocketDisconnect:
        print("React Dashboard Disconnected.")


@app.post("/upload")
async def upload_logs(file: UploadFile = File(...)):
    content = await file.read()
    logs_array = []
    
    filename = file.filename.lower()
    if filename.endswith(".json"):
        try:
            data = json.loads(content)
            if isinstance(data, list):
                if len(data) > 0 and isinstance(data[0], dict):
                    logs_array = [d.get("message", d.get("log", json.dumps(d))) for d in data]
                else:
                    logs_array = [str(item) for item in data]
            else:
                logs_array = [json.dumps(data)]
        except Exception as e:
            return {"error": f"Failed to parse JSON: {str(e)}"}
            
    elif filename.endswith(".csv"):
        import csv
        from io import StringIO
        try:
            text_content = content.decode("utf-8")
            csv_reader = csv.reader(StringIO(text_content))
            headers = next(csv_reader, None)  # Skip header
            
            for row in csv_reader:
                if row:
                    logs_array.append(" ".join(row))
        except Exception as e:
            return {"error": f"Failed to parse CSV: {str(e)}"}
    else:
        return {"error": "Only CSV and JSON files are supported"}
        
    if not logs_array:
        return {"error": "No logs found in file"}
        
    responses = []
    
    for raw_log in logs_array:
        anomalies_detected = detector.detect_anomalies([raw_log])
        parsed = detector.parse_log(raw_log)
        level = parsed.get("level", "INFO")
        color = "text-emerald-400" if level == "INFO" else "text-yellow-400" if level == "WARNING" else "text-red-500 font-bold"
        
        payload = {
            "type": level,
            "time": parsed.get("timestamp", datetime.now().strftime("%H:%M:%S")),
            "text": parsed.get("message", raw_log),
            "color": color,
            "isCrit": level in ["CRITICAL", "ERROR", "FATAL"],
            "is_anomaly": False
        }
        
        if len(anomalies_detected) > 0:
            a = anomalies_detected[0]
            payload["is_anomaly"] = True
            payload["anomaly_data"] = {
                "alertTitle": a.get("anomaly_type", "Unknown Anomaly"),
                "alertDesc": f"AI Confidence Score: {a.get('anomaly_score', '98.5')}%. Severity inferred as {a.get('severity', 'UNKNOWN')}.",
                "actionTitle": "Initiating Autonomous Healer Protocol",
                "actionReason": a.get("healing_action", "Manual investigation required"),
                "actionColor": "red" if a.get("severity") == "CRITICAL" else "orange"
            }
            
        responses.append(payload)
        
    return {"status": "success", "processed_count": len(logs_array), "results": responses}

if __name__ == "__main__":
    uvicorn.run("api_server:app", host="0.0.0.0", port=8000, reload=True)
