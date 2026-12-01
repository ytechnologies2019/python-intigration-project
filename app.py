import time
import os
from flask import Flask, jsonify

app = Flask(__name__)

# Simulate a slow initialization (e.g., loading ML models or warming up cache)
STARTUP_DELAY = int(os.getenv("STARTUP_DELAY", "15"))
start_time = time.time()
is_ready = False

@app.route("/")
def index():
    return jsonify({
        "status": "running",
        "message": "Hello from Kubernetes!",
        "uptime_seconds": round(time.time() - start_time, 2)
    }), 200

# Startup Probe Endpoint
@app.route("/startup")
def startup():
    global is_ready
    elapsed = time.time() - start_time
    if elapsed < STARTUP_DELAY:
        return jsonify({
            "status": "starting",
            "elapsed": round(elapsed, 2),
            "required": STARTUP_DELAY
        }), 503
    is_ready = True
    return jsonify({"status": "started"}), 200

# Liveness Probe Endpoint (Checks if the app process is alive and not deadlocked)
@app.route("/healthz")
def healthz():
    return jsonify({"status": "healthy"}), 200

# Readiness Probe Endpoint (Checks if the app is ready to accept traffic)
@app.route("/readyz")
def readyz():
    if not is_ready:
        return jsonify({"status": "not_ready"}), 503
    return jsonify({"status": "ready"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
