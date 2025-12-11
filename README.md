# Infilect Retail AI Pipeline

This project implements a microservices-based AI pipeline for retail product detection and grouping.

## Architecture
The system consists of 4 microservices communicating via HTTP/REST:
1.  **Gateway Service (Port 5000)**: Entry point for the client. Orchestrates the flow.
2.  **Detection Service (Port 5001)**: Uses **YOLOv8** (Ultralytics) to detect retail products.
3.  **Grouping Service (Port 5002)**: Uses **HSV Histogram Correlation** and Connected Components to group visually similar products (e.g., same brand).
4.  **Visualization Service (Port 5003)**: Draws bounding boxes and color-coded groups on the image using OpenCV.

## Requirements
- Python 3.8+
- pip

## Installation

1.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

2.  **Install dependencies**:
    ```bash
    pip install flask requests pillow ultralytics opencv-python-headless numpy
    ```
    *(Note: The first time you run the detection service, it will download the YOLOv8 model weights ~6MB)*

## Running the Application

You can start all services simultaneously using the provided helper script:

```bash
python run_services.py
```

Or run each service in a separate terminal:
```bash
# Terminal 1
python services/detection_service/app.py
# Terminal 2
python services/grouping_service/app.py
# Terminal 3
python services/visualization_service/app.py
# Terminal 4
python services/gateway/app.py
```

## Usage API

**Endpoint**: `POST http://localhost:5000/process`
**Payload**: `multipart/form-data` with `image` file.

### Example using cURL:
```bash
curl -X POST -F "image=@/path/to/shelf_image.jpg" http://localhost:5000/process
```

### JSON Response Format:
```json
{
  "latency_ms": 1250.5,
  "objects": [
    {
      "bbox": [100, 200, 150, 400],
      "brand_group_id": 0,
      "confidence": 0.88,
      "label": "bottle"
    },
    ...
  ],
  "visualization_url": "output/annotated_20231209_....jpg"
}
```

## Deliverables Checklist
- [x] Flask Server (Gateway)
- [x] Detection Model (YOLOv8 Open Source)
- [x] Product Grouping (Visual Similarity Algorithm)
- [x] Microservices Architecture
- [x] Visualization
