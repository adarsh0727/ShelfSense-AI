# services/grouping_service/routes.py
from flask import Blueprint, request, jsonify
import numpy as np
import cv2
import json
from grouping import group_detections

grouping_bp = Blueprint("grouping", __name__)

@grouping_bp.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "Grouping Service", 
        "status": "running", 
        "endpoints": ["/health", "/group"]
    })

@grouping_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status":"ok"})

@grouping_bp.route("/group", methods=["POST"])
def group():
    try:
        if "image" not in request.files:
            return jsonify({"error":"no image provided"}), 400
        
        img_bytes = request.files["image"].read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        detections_str = request.form.get("detections")
        if not detections_str:
             return jsonify({"groups": []})
        detections = json.loads(detections_str)

        groups = group_detections(img, detections)
        return jsonify({"groups": groups})

    except Exception as e:
        return jsonify({"error": str(e), "trace": "grouping_service"}), 500
