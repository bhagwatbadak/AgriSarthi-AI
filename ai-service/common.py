"""
AgriSarthi AI - shared helpers
------------------------------
Code used by BOTH detect.py (command line) and server.py (web API), so we
write it once instead of copy-pasting it.
"""

import cv2

# BGR colours (OpenCV uses Blue-Green-Red order, NOT Red-Green-Blue).
GREEN = (0, 200, 0)   # healthy leaf
RED = (0, 0, 255)     # any disease

HEALTHY_CLASS = "healthy_leaf"

# Short farmer-friendly advice shown on the website for each class.
# Keys MUST match the class names in data.yaml.
# NOTE: general guidance only - confirm with a local agriculture officer.
DISEASE_INFO = {
    "healthy_leaf": {
        "title": "Healthy leaf",
        "advice": "No disease detected. Keep up regular watering and monitoring.",
    },
    "bacterial_blight": {
        "title": "Bacterial blight",
        "advice": "Remove infected leaves, avoid overhead watering and use certified disease-free seed. Copper-based sprays may help.",
    },
    "leaf_rust": {
        "title": "Leaf rust",
        "advice": "Remove heavily infected leaves, improve air circulation and consider a suitable fungicide.",
    },
    "powdery_mildew": {
        "title": "Powdery mildew",
        "advice": "Reduce humidity, space plants for airflow and apply sulphur-based or recommended fungicide.",
    },
    "early_blight": {
        "title": "Early blight",
        "advice": "Remove lower infected leaves, rotate crops yearly and apply a recommended fungicide.",
    },
    "late_blight": {
        "title": "Late blight",
        "advice": "Spreads fast in cool, wet weather. Remove and destroy infected plants and contact your agriculture officer quickly.",
    },
    "leaf_spot": {
        "title": "Leaf spot",
        "advice": "Avoid wetting leaves, remove spotted leaves and keep the field free of plant debris.",
    },
}


def draw_detections(frame, result, class_names):
    """
    Draw one rectangle + label for every object YOLO found.

    frame       : the image as a NumPy array (height x width x 3, BGR)
    result      : ONE ultralytics 'Results' object (model(...)[0])
    class_names : dict like {0: 'healthy_leaf', 1: 'bacterial_blight', ...}
    """
    for box in result.boxes:
        # box.xyxy[0] = [left, top, right, bottom] corners in pixels (float)
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])      # confidence 0.0 - 1.0
        cls_id = int(box.cls[0])       # class number, e.g. 5
        name = class_names[cls_id]     # class text, e.g. 'late_blight'

        colour = GREEN if name == HEALTHY_CLASS else RED
        cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 2)

        # max(..., 0) stops the text going off the top edge of the image
        cv2.putText(frame, f"{name} {conf:.2f}", (x1, max(y1 - 10, 0)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
    return frame
