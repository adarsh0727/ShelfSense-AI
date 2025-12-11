from flask import Blueprint, request, jsonify, render_template, send_from_directory
import requests, os, json, time

gateway_bp = Blueprint("gateway", __name__)

DETECTION_URL = os.environ.get("DETECTION_URL", "http://detection:5001/detect")
GROUP_URL = os.environ.get("GROUP_URL", "http://grouping:5002/group")
VIZ_URL = os.environ.get("VIZ_URL", "http://visualization:5003/visualize")
OUTPUT_DIR = os.environ.get("OUT_DIR", os.path.abspath("output"))

@gateway_bp.route("/")
def home():
    return render_template("index.html")

@gateway_bp.route("/output/<path:filename>")
def serve_output(filename):
    return send_from_directory(OUTPUT_DIR, filename)

@gateway_bp.route("/process", methods=["POST"])
def process_image():
    start = time.time()

    if "image" not in request.files:
        return jsonify({"error": "Image missing"}), 400

    img_bytes = request.files["image"].read()

    # ----- 1. Detection -----
    files = {"image": ("image.jpg", img_bytes)}
    try:
        det_res = requests.post(DETECTION_URL, files=files).json()
    except Exception as e:
        return jsonify({"error": f"Detection service failed: {e}"}), 500
    detections = det_res.get("detections", [])

    # ----- 2. Grouping -----
    # Forward image for visual analysis
    files = {"image": ("image.jpg", img_bytes)}
    data = {"detections": json.dumps(detections)}
    try:
        grp_res = requests.post(GROUP_URL, files=files, data=data).json()
    except Exception as e:
         return jsonify({"error": f"Grouping service failed: {e}"}), 500
    groups = grp_res.get("groups", [])

    # ----- 3. Visualization -----
    files = {"image": ("image.jpg", img_bytes)}
    data = {"data": json.dumps({"detections": detections, "groups": groups})}
    try:
        viz_res = requests.post(VIZ_URL, files=files, data=data).json()
    except Exception as e:
         return jsonify({"error": f"Visualization service failed: {e}"}), 500
    viz_path = viz_res.get("visualization_path")

    # Generate Web URL
    if viz_path:
        filename = os.path.basename(viz_path)
        viz_url = f"/output/{filename}"
    else:
        viz_url = ""

    # map detections to groups
    det_to_gid = {}
    for g in groups:
        for mem in g["members"]:
            det_to_gid[mem] = g["id"]

    objects = []
    for idx, d in enumerate(detections):
        objects.append({
            "bbox": d["bbox"],
            "label": d["label"],
            "confidence": d["confidence"],
            "brand_group_id": det_to_gid.get(idx, -1)
        })

    latency_ms = (time.time() - start) * 1000
    return jsonify({
        "objects": objects,
        "visualization_url": viz_url,
        "latency_ms": latency_ms
    })
