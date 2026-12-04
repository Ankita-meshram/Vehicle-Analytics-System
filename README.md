# Vehicle Analytics System

An AI-powered Vehicle Analytics System that uses computer vision and deep learning to detect and monitor vehicles from traffic video footage.

The system processes traffic videos and displays vehicle detection results through a web-based analytics dashboard.

## Features

- Real-time vehicle detection from video footage
- Vehicle classification:
  - Cars
  - Buses
  - Trucks
  - Motorcycles
- Live video feed with detection bounding boxes
- Vehicle detection statistics
- Start and Stop detection controls
- Recent vehicle detection events
- Web-based analytics dashboard

## Technologies Used

### AI and Computer Vision
- Python
- YOLOv8
- ONNX Runtime
- OpenCV

### Backend
- Flask
- Flask-CORS

### Frontend
- React.js
- Vite
- JavaScript
- CSS

## Screenshots
<img width="959" height="607" alt="image" src="https://github.com/user-attachments/assets/71b31c1d-8308-421e-9812-c27e36371410" />

## Project Structure

```text
Vehicle-Analytics-System/
│
├── backend/
│   ├── app.py
│   ├── detection.py
│   ├── requirements.txt
│   └── models/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── style.css
│   ├── package.json
│   └── index.html
│
├── models/
│   └── yolov8n.onnx
│
├── videos/
│   └── traffic.mp4
│
├── database/
├── runs/
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Ankita-meshram/Vehicle-Analytics-System.git
cd Vehicle-Analytics-System
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Model and Video Setup

Make sure the following files are available:

- `models/yolov8n.onnx`
- `videos/traffic.mp4`

The ONNX model must be placed at the path expected by the detection code.

### 4. Start the Backend

From the backend directory:

```bash
python app.py
```

Backend API:

```text
http://127.0.0.1:5000
```

### 5. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the dashboard in your browser:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend status |
| POST | `/api/start` | Start vehicle detection |
| POST | `/api/stop` | Stop vehicle detection |
| GET | `/api/analytics` | Get vehicle analytics |
| GET | `/video_feed` | View live detection feed |

## How It Works

1. The system reads traffic video footage.
2. YOLOv8 processes video frames through ONNX Runtime.
3. OpenCV handles image processing and bounding boxes.
4. Flask provides APIs and the video stream.
5. React displays vehicle detections and analytics.

## Current Limitations

- Vehicle counts currently represent frame-by-frame detections, not unique vehicles.
- Vehicle colour classification is not implemented yet.
- Vehicle tracking and direction detection are not implemented yet.
- Detection currently uses a video file as input
