import subprocess
import time
import sys
import os

services = [
    {"path": "services/detection_service/app.py", "port": 5001, "name": "Detection"},
    {"path": "services/grouping_service/app.py", "port": 5002, "name": "Grouping"},
    {"path": "services/visualization_service/app.py", "port": 5003, "name": "Visualization"},
    {"path": "services/gateway/app.py", "port": 5000, "name": "Gateway"},
]

processes = []

def start_services():
    os.makedirs("output", exist_ok=True)
    os.environ["OUT_DIR"] = os.path.abspath("output")

    print("Starting Microservices...")
    for s in services:
        print(f" > Launching {s['name']} on port {s['port']}...")
        env = os.environ.copy()
        env["PORT"] = str(s["port"])
        
        
        if s["name"] == "Gateway":
            env["DETECTION_URL"] = "http://localhost:5001/detect"
            env["GROUP_URL"] = "http://localhost:5002/group"
            env["VIZ_URL"] = "http://localhost:5003/visualize"
        p = subprocess.Popen([sys.executable, s["path"]], env=env)
        processes.append(p)
    
    print("\nAll services started. Press Ctrl+C to stop.")
    print("Gateway is listening at http://localhost:5000")

def stop_services():
    print("\nStopping services...")
    for p in processes:
        p.terminate()
    print("Done.")

if __name__ == "__main__":
    try:
        start_services()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        stop_services()
