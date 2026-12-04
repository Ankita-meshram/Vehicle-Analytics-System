from flask import Flask, jsonify, Response
from flask_cors import CORS
from datetime import datetime, timezone
from threading import Thread, Event, Lock
from pathlib import Path
import cv2
import time

import detection

app = Flask(__name__)
CORS(app)

stop_event = Event()
data_lock = Lock()

state = {
    "running": False,
    "error": None,
    "total_vehicles": 0,
    "vehicle_counts": {
        "car": 0,
        "bus": 0,
        "truck": 0,
        "motorcycle": 0
    },
    "events": [],
    "latest_frame": None
}


def process_video():

    video_path = detection.VIDEO_PATH
    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        with data_lock:
            state["error"] = f"Cannot open video: {video_path}"
            state["running"] = False
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 25

    frame_delay = 1.0 / fps
    event_id = 0

    try:
        while not stop_event.is_set():

            ret, frame = cap.read()

            if not ret:
                break

            detections = detection.detect_vehicles(frame)
            frame_counts = {
                "car": 0,
                "bus": 0,
                "truck": 0,
                "motorcycle": 0
            }

            new_events = []

            for box, confidence, class_id in detections:

                x, y, w, h = box
                vehicle_name = detection.VEHICLE_CLASSES[class_id]
                vehicle_type = vehicle_name.lower()

                frame_counts[vehicle_type] += 1

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                label = f"{vehicle_name}: {confidence:.2f}"

                cv2.putText(
                    frame,
                    label,
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                event_id += 1

                new_events.append({
                    "id": event_id,
                    "vehicle_id": None,
                    "vehicle_type": vehicle_type,
                    "color": "Unknown",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "direction": "Unknown"
                })

            cv2.putText(
                frame,
                f"Vehicles in frame: {len(detections)}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

            success, buffer = cv2.imencode(
                ".jpg",
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, 80]
            )

            if success:
                with data_lock:
                    state["latest_frame"] = buffer.tobytes()

                    for vehicle_type, count in frame_counts.items():
                        state["vehicle_counts"][vehicle_type] += count

                    state["total_vehicles"] += len(detections)
                    state["events"].extend(new_events)
                    state["events"] = state["events"][-50:]

            time.sleep(frame_delay)

    except Exception as error:
        with data_lock:
            state["error"] = str(error)

    finally:
        cap.release()

        with data_lock:
            state["running"] = False


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "Vehicle Analytics API is running"
    })


@app.post("/api/start")
def start_detection():

    with data_lock:
        if state["running"]:
            return jsonify({
                "message": "Detection is already running"
            })

        state["running"] = True
        state["error"] = None
        state["total_vehicles"] = 0
        state["vehicle_counts"] = {
            "car": 0,
            "bus": 0,
            "truck": 0,
            "motorcycle": 0
        }
        state["events"] = []
        state["latest_frame"] = None

    stop_event.clear()

    thread = Thread(target=process_video, daemon=True)
    thread.start()

    return jsonify({
        "message": "Vehicle detection started"
    })


@app.post("/api/stop")
def stop_detection():

    stop_event.set()

    return jsonify({
        "message": "Stop request received"
    })


@app.get("/api/analytics")
def analytics():

    with data_lock:
        return jsonify({
            "total_vehicles": state["total_vehicles"],
            "vehicle_counts": state["vehicle_counts"].copy(),
            "color_counts": {},
            "events": list(reversed(state["events"])),
            "is_sample_data": False,
            "is_running": state["running"],
            "error": state["error"]
        })


@app.get("/video_feed")
def video_feed():

    def generate():

        while True:

            with data_lock:
                frame = state["latest_frame"]
                running = state["running"]

            if frame is not None:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + frame
                    + b"\r\n"
                )

            elif not running:
                break

            time.sleep(0.03)

    return Response(
        generate(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
