"""Starts the API, runs final_check.py, then stops the API."""
import subprocess
import sys
import time

import requests

server = subprocess.Popen([sys.executable, "run_api.py"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
try:
    for _ in range(30):
        try:
            if requests.get("http://127.0.0.1:8000/health", timeout=2).status_code == 200:
                break
        except Exception:
            time.sleep(1)
    else:
        print("Server did not start. Run run_api.py directly and paste the error.")
        sys.exit(1)
    subprocess.run([sys.executable, "final_check.py"])
finally:
    server.terminate()
    print("Server stopped.")