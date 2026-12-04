from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app)

SAMPLE_EVENTS = [
    {
        "id": 1,
        "vehicle_id": 101,
        "vehicle_type": "car",
        "color": "white",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "direction": "in"
    }
]

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "message": "Vehicle Analytics API is running"})

@app.get("/api/analytics")
def analytics():
    counts = {"car": 0, "bus": 0, "truck": 0, "motorcycle": 0}
    colors = {}
    for event in SAMPLE_EVENTS:
        vehicle_type = event["vehicle_type"]
        counts[vehicle_type] = counts.get(vehicle_type, 0) + 1
        color = event["color"]
        colors[color] = colors.get(color, 0) + 1
    return jsonify({
        "total_vehicles": len(SAMPLE_EVENTS),
        "vehicle_counts": counts,
        "color_counts": colors,
        "events": SAMPLE_EVENTS[-20:][::-1],
        "is_sample_data": True
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)