"""
AgriSarthi AI - Web API (Flask)
-------------------------------
Connects the YOLO model to the website. The browser (planthealth.html) sends a
photo here; we run the model and reply with JSON (+ an annotated image).

Run:
    python server.py                       # http://127.0.0.1:8000
Environment variables (all optional):
    AGRISARTHI_WEIGHTS   path to weights file   (default weights/best.pt)
    ALLOWED_ORIGINS      comma-separated website origins allowed to call us
                         (default "*" = anyone; set your real site in production!)
    PORT                 port number (default 8000)

Endpoints:
    GET  /health    -> {"status": "ok", "model_loaded": true/false}
    POST /predict   -> multipart form: image=<file>, conf=<0-1, optional>
"""

import base64
import os
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

from common import DISEASE_INFO, HEALTHY_CLASS, draw_detections

BASE_DIR = Path(__file__).resolve().parent
WEIGHTS = Path(os.environ.get("AGRISARTHI_WEIGHTS", BASE_DIR / "weights" / "best.pt"))
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "*").split(",")]
MAX_UPLOAD_MB = 10

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024   # reject huge uploads
CORS(app, origins=ALLOWED_ORIGINS)   # browsers block cross-site calls unless CORS allows them

# The model is loaded ONCE when the server starts, not on every request
# (loading takes seconds; predicting takes milliseconds).
model = None


def load_model():
    """Load YOLO weights if the file exists. Import is inside so tests can run without torch."""
    global model
    if WEIGHTS.exists():
        from ultralytics import YOLO
        model = YOLO(str(WEIGHTS))
        print(f"Model loaded from {WEIGHTS}")
    else:
        print(f"WARNING: weights not found at {WEIGHTS}. /predict will return 503 until you train a model.")


@app.get("/health")
def health():
    return jsonify(status="ok", model_loaded=model is not None)


@app.post("/predict")
def predict():
    # --- 1. Validate the request -------------------------------------------
    if model is None:
        return jsonify(error="Model not loaded. Train a model and place best.pt in ai-service/weights/"), 503
    if "image" not in request.files:
        return jsonify(error="Send the photo as form field 'image'"), 400

    try:
        conf = min(max(float(request.form.get("conf", 0.4)), 0.01), 0.99)
    except ValueError:
        return jsonify(error="'conf' must be a number"), 400

    # --- 2. Bytes -> OpenCV image ---------------------------------------------
    # The upload arrives as raw bytes. frombuffer makes a 1-D byte array,
    # imdecode turns the compressed JPEG/PNG into a pixel array.
    raw = np.frombuffer(request.files["image"].read(), dtype=np.uint8)
    frame = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify(error="Could not decode the image. Use JPG or PNG."), 400

    # --- 3. Run the model ---------------------------------------------------------
    result = model(frame, conf=conf)[0]

    detections = []
    for box in result.boxes:
        label = model.names[int(box.cls[0])]
        detections.append({
            "label": label,
            "confidence": round(float(box.conf[0]), 4),
            "box": [round(float(v), 1) for v in box.xyxy[0]],   # [x1, y1, x2, y2] pixels
            "info": DISEASE_INFO.get(label, {}),
        })
    detections.sort(key=lambda d: d["confidence"], reverse=True)   # best first

    # --- 4. Annotated picture as base64 text (easy to put in an <img>) -------------
    annotated = draw_detections(frame.copy(), result, model.names)
    ok, jpg = cv2.imencode(".jpg", annotated)
    image_b64 = base64.b64encode(jpg.tobytes()).decode("ascii") if ok else None

    diseased = [d for d in detections if d["label"] != HEALTHY_CLASS]
    return jsonify(
        count=len(detections),
        disease_detected=len(diseased) > 0,
        detections=detections,
        annotated_image=image_b64,
    )


if __name__ == "__main__":
    load_model()
    # debug=False: debug mode lets anyone run code on your machine - never expose it.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)
