import cv2
import numpy as np
import onnxruntime as ort

from pathlib import Path

# ---------------- PROJECT PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_PATH = BASE_DIR / "videos" / "traffic.mp4"
MODEL_PATH = BASE_DIR / "models" / "yolov8n.onnx"

OUTPUT_DIR = BASE_DIR / "runs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "vehicle_detection.mp4"

# ---------------- VEHICLE CLASSES ----------------

VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

CONFIDENCE_THRESHOLD = 0.35
IOU_THRESHOLD = 0.45

# ---------------- CHECK FILES ----------------

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"ONNX model not found: {MODEL_PATH}"
    )

if not VIDEO_PATH.exists():
    raise FileNotFoundError(
        f"Video not found: {VIDEO_PATH}"
    )

# ---------------- LOAD ONNX MODEL ----------------

print("Loading ONNX model...")

session = ort.InferenceSession(
    str(MODEL_PATH),
    providers=["CPUExecutionProvider"]
)

input_info = session.get_inputs()[0]
input_name = input_info.name

input_height = input_info.shape[2]
input_width = input_info.shape[3]

if not isinstance(input_width, int):
    input_width = 640

if not isinstance(input_height, int):
    input_height = 640

print("ONNX model loaded successfully!")
print("Input size:", input_width, input_height)
print("Using CPU execution.")

# ---------------- IMAGE PREPROCESSING ----------------

def preprocess(frame):

    original_height, original_width = frame.shape[:2]

    scale = min(
        input_width / original_width,
        input_height / original_height
    )

    new_width = int(original_width * scale)
    new_height = int(original_height * scale)

    resized = cv2.resize(
        frame,
        (new_width, new_height)
    )

    canvas = np.full(
        (input_height, input_width, 3),
        114,
        dtype=np.uint8
    )

    pad_x = (input_width - new_width) // 2
    pad_y = (input_height - new_height) // 2

    canvas[
        pad_y:pad_y + new_height,
        pad_x:pad_x + new_width
    ] = resized

    image = cv2.cvtColor(
        canvas,
        cv2.COLOR_BGR2RGB
    )

    image = image.astype(np.float32) / 255.0

    image = np.transpose(image, (2, 0, 1))
    image = np.expand_dims(image, axis=0)

    return image, scale, pad_x, pad_y


# ---------------- VEHICLE DETECTION ----------------

def detect_vehicles(frame):

    image, scale, pad_x, pad_y = preprocess(frame)

    outputs = session.run(
        None,
        {input_name: image}
    )

    predictions = outputs[0]

    predictions = np.squeeze(predictions)

    # Standard YOLOv8 detection output:
    # (84, 8400) or (8400, 84)
    if predictions.ndim != 2:
        raise ValueError(
            f"Unsupported ONNX output shape: {predictions.shape}"
        )

    if predictions.shape[0] < predictions.shape[1]:
        predictions = predictions.T

    if predictions.shape[1] != 84:
        raise ValueError(
            "Expected standard YOLOv8 output with "
            "4 box values and 80 class scores. "
            f"Received shape: {predictions.shape}"
        )

    boxes = []
    scores = []
    class_ids = []

    for prediction in predictions:

        class_scores = prediction[4:]

        class_id = int(np.argmax(class_scores))
        confidence = float(class_scores[class_id])

        if class_id not in VEHICLE_CLASSES:
            continue

        if confidence < CONFIDENCE_THRESHOLD:
            continue

        center_x, center_y, width, height = prediction[:4]

        x1 = (center_x - width / 2 - pad_x) / scale
        y1 = (center_y - height / 2 - pad_y) / scale
        x2 = (center_x + width / 2 - pad_x) / scale
        y2 = (center_y + height / 2 - pad_y) / scale

        original_height, original_width = frame.shape[:2]

        x1 = int(np.clip(x1, 0, original_width - 1))
        y1 = int(np.clip(y1, 0, original_height - 1))
        x2 = int(np.clip(x2, 0, original_width - 1))
        y2 = int(np.clip(y2, 0, original_height - 1))

        if x2 <= x1 or y2 <= y1:
            continue

        boxes.append([
            x1, y1, x2 - x1, y2 - y1
        ])

        scores.append(confidence)
        class_ids.append(class_id)

    detections = []

    # Apply NMS separately for each vehicle category.
    for class_id in VEHICLE_CLASSES:

        indices = [
            i for i, cid in enumerate(class_ids)
            if cid == class_id
        ]

        if not indices:
            continue

        class_boxes = [boxes[i] for i in indices]
        class_scores = [scores[i] for i in indices]

        selected = cv2.dnn.NMSBoxes(
            class_boxes,
            class_scores,
            CONFIDENCE_THRESHOLD,
            IOU_THRESHOLD
        )

        for index in np.array(selected).flatten():

            original_index = indices[int(index)]

            detections.append((
                boxes[original_index],
                scores[original_index],
                class_ids[original_index]
            ))

    return detections


if __name__ == "__main__":
# ---------------- OPEN VIDEO ----------------


    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        raise FileNotFoundError(
            f"Cannot open video: {VIDEO_PATH}"
        )

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0:
        fps = 25

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    out = cv2.VideoWriter(
        str(OUTPUT_PATH),
        fourcc,
        fps,
        (width, height)
    )

    if not out.isOpened():
        cap.release()
        raise RuntimeError("Could not create output video.")

    # ---------------- PROCESS VIDEO ----------------

    frame_number = 0
    total_detections = 0

    vehicle_counts = {
        "Car": 0,
        "Motorcycle": 0,
        "Bus": 0,
        "Truck": 0
    }

    print("\nVehicle detection started...")
    print("Press Q to stop.")

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            frame_number += 1

            detections = detect_vehicles(frame)

            frame_vehicle_count = len(detections)

            for box, confidence, class_id in detections:

                x, y, w, h = box

                vehicle_name = VEHICLE_CLASSES[class_id]

                vehicle_counts[vehicle_name] += 1
                total_detections += 1

                # Draw bounding box
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                # Draw vehicle label
                label = (
                    f"{vehicle_name}: {confidence:.2f}"
                )

                cv2.putText(
                    frame,
                    label,
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            # Display frame count
            cv2.putText(
                frame,
                f"Vehicles in frame: {frame_vehicle_count}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

            out.write(frame)

            cv2.imshow(
                "Vehicle Detection - ONNX Runtime",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        cap.release()
        out.release()
        cv2.destroyAllWindows()

    # ---------------- FINAL RESULTS ----------------

    print("\nVehicle detection completed!")

    print("Frames processed:", frame_number)
    print("Total vehicle detections:", total_detections)

    print("\nVehicle category counts:")

    for vehicle, count in vehicle_counts.items():
        print(f"{vehicle}: {count}")

    print("\nOutput saved to:")
    print(OUTPUT_PATH)
