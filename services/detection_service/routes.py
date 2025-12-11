# services/detection_service/routes.py
import io
from flask import Blueprint, request, jsonify
from PIL import Image
from model import yolo_model

detection_bp = Blueprint("detection", __name__)

@detection_bp.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "Detection Service", 
        "status": "running", 
        "endpoints": ["/health", "/detect"]
    })

@detection_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status":"ok", "model_loaded": yolo_model.model is not None})

@detection_bp.route("/detect", methods=["POST"])
def detect():
    if "image" not in request.files:
        return jsonify({"error":"no image provided"}), 400
    
    img_bytes = request.files["image"].read()
    try:
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    except Exception as e:
        return jsonify({"error": "Invalid image format", "details": str(e)}), 400

    try:
        results = yolo_model.predict(img)
    except Exception as e:
        return jsonify({"error": str(e)}), 503

    detections = []
    for r in results:
        boxes = r.boxes
        for box in boxes:
            coords = box.xyxy[0].tolist()
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            label = yolo_model.model.names[cls_id]
            
            detections.append({
                "bbox": [int(x) for x in coords],
                "confidence": round(conf, 4),
                "label": label
            })

    return jsonify({"detections": detections})
