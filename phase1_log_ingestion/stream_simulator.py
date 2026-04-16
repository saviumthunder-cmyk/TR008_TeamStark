import time
import queue
import threading
import random

class LogStreamSimulator:
    def __init__(self, logs, replay_speed=1.0, inject_anomalies=False):
        """
        logs: list of log strings or objects
        replay_speed: multiplier for replay. 1.0 = original speed (not implemented fully for original speed since no timestamp parsing yet). If >0 wait.
        """
        self.logs = logs
        self.replay_speed = replay_speed
        self.inject_anomalies = inject_anomalies
        self.q = queue.Queue(maxsize=10000)
        self.stop_event = threading.Event()
        self.thread = None
        
        self.anomaly_types = [
            "CRITICAL: User database connection refused",
            "FATAL: OutOfMemoryError in processing thread",
            "ERROR: NullPointerException at com.app.Main.run(Main.java:42)",
            "Timeout waiting for response from service A",
            "Multiple failed login attempts from IP 10.0.0.99"
        ]

    def start(self):
        self.thread = threading.Thread(target=self._stream_loop)
        self.thread.daemon = True
        self.thread.start()
        
    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join()

    def _stream_loop(self):
        for log in self.logs:
            if self.stop_event.is_set():
                break
                
            # Simulate anomaly injection
            if self.inject_anomalies and random.random() < 0.05: # 5% chance
                anomaly = random.choice(self.anomaly_types)
                if isinstance(log, dict):
                    # hacky way to inject in structured dict
                    log = {"raw_log": anomaly, "injected_anomaly": True}
                else:
                    log = anomaly
                    
            try:
                self.q.put(log, timeout=1)
                if self.replay_speed > 0:
                    time.sleep(0.001 / self.replay_speed) # Fake sleeping for streaming demo
            except queue.Full:
                continue
                
    def get_stream(self):
        while not self.stop_event.is_set() or not self.q.empty():
            try:
                yield self.q.get(timeout=0.1)
            except queue.Empty:
                continue
