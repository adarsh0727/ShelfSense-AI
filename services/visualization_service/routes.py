# services/visualization_service/routes.py
from flask import Blueprint, request, jsonify
import numpy as np
import cv2
import json
import os
from drawer import draw_detections

viz_bp = Blueprint("visualization", __name__)

OUT_DIR = os.environ.get("OUT_DIR", "output")
os.makedirs(OUT_DIR, exist_ok=True)

@viz_bp.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "Visualization Service", 
        "status": "running", 
        "endpoints": ["/health", "/visualize"]
    })

@viz_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status":"ok"})

@viz_bp.route("/visualize", methods=["POST"])
def visualize():
    if "image" not in request.files:
        return jsonify({"error":"no image provided"}), 400
    
    img_bytes = request.files["image"].read()
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    data_str = request.form.get("data")
    if not data_str:
        return jsonify({"error":"no data provided"}), 400
    
    payload = json.loads(data_str)
    detections = payload.get("detections", [])
    groups = payload.get("groups", [])

    try:
        out_path = draw_detections(img, detections, groups, OUT_DIR)
        return jsonify({"visualization_path": out_path})
    except Exception as e:
        return jsonify({"error": str(e), "trace": "viz_service"}), 500
