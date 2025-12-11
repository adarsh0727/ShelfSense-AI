# services/visualization_service/drawer.py
import cv2
import os
from datetime import datetime

def color_for_id(gid):
    base_colors = [
        (255, 0, 0),
        (0, 255, 0),
        (0, 0, 255),
        (255, 255, 0),
        (255, 0, 255),
        (0, 255, 255)
    ]
    return base_colors[gid % len(base_colors)]

def draw_detections(img, detections, groups, output_dir):
    # Map detection idx -> group id
    det_to_gid = {}
    for g in groups:
        gid = g.get("id")
        for mem in g.get("members", []):
            det_to_gid[mem] = gid

    # draw boxes
    for idx, d in enumerate(detections):
        bbox = d.get("bbox", [0,0,0,0])
        x1,y1,x2,y2 = map(int, bbox)
        gid = det_to_gid.get(idx, -1)
        
        # Use a distinct color for grouped items, default for others
        color = color_for_id(gid if gid >= 0 else 0)
        
        cv2.rectangle(img, (x1,y1), (x2,y2), color, 2)
        label = f"g{gid}|{d.get('confidence',0):.2f}"
        cv2.putText(img, label, (x1, max(0,y1-8)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    fname = f"annotated_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
    out_path = os.path.join(output_dir, fname)
    cv2.imwrite(out_path, img)
    return out_path
