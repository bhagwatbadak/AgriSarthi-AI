"""
AgriSarthi AI - Crop Disease Detection: INFERENCE script (command line)
-----------------------------------------------------------------------
Runs a trained YOLOv8 model on:
    * one image        -> saves an annotated copy
    * a video file     -> shows a live window
    * a webcam (0)     -> shows a live window

Usage:
    python detect.py --source leaf.jpg --weights weights/best.pt
    python detect.py --source 0 --weights weights/best.pt            # webcam
    python detect.py --source field.mp4 --weights weights/best.pt    # video
Press  q  in the video window to quit.
"""

import argparse
import time
from pathlib import Path

import cv2
from ultralytics import YOLO

from common import draw_detections

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def run_on_image(model, source, conf_thresh, out_path):
    """Detect on ONE image file and save the annotated result."""
    frame = cv2.imread(source)                      # BGR NumPy array, or None if unreadable
    if frame is None:
        raise FileNotFoundError(f"Could not read image: {source}")

    # model(frame) returns a LIST (one item per image). We sent one -> take [0].
    result = model(frame, conf=conf_thresh)[0]
    frame = draw_detections(frame, result, model.names)

    cv2.imwrite(out_path, frame)
    print(f"Saved annotated image to {out_path}")
    print(f"Detections: {len(result.boxes)}")
    for box in result.boxes:
        print(f"  - {model.names[int(box.cls[0])]}  confidence={float(box.conf[0]):.2f}")


def run_on_stream(model, source, conf_thresh):
    """Detect frame-by-frame on a webcam index (e.g. '0') or a video file."""
    # A webcam is given as a number; a video as a file path.
    cap = cv2.VideoCapture(int(source) if str(source).isdigit() else source)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video source: {source}")

    smoothed_fps = 0.0
    prev_time = time.time()

    while True:
        ok, frame = cap.read()      # ok=False when the video ends / camera fails
        if not ok:
            break

        result = model(frame, conf=conf_thresh)[0]
        frame = draw_detections(frame, result, model.names)

        # FPS = frames per second. We smooth it so the number doesn't jitter.
        now = time.time()
        instant_fps = 1.0 / (now - prev_time) if now != prev_time else 0.0
        prev_time = now
        smoothed_fps = instant_fps if smoothed_fps == 0 else 0.9 * smoothed_fps + 0.1 * instant_fps
        cv2.putText(frame, f"FPS: {smoothed_fps:.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        cv2.imshow("AgriSarthi AI - Crop Disease Detection", frame)
        # waitKey(1) waits 1 ms for a key; 0xFF masks the result to one byte.
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()               # free the camera / file
    cv2.destroyAllWindows()


def main():
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Run crop disease detection inference")
    parser.add_argument("--weights", type=str, default=str(base_dir / "weights" / "best.pt"),
                        help="Path to trained YOLO weights")
    parser.add_argument("--source", type=str, required=True,
                        help="Image path, video path, or webcam index (e.g. 0)")
    parser.add_argument("--conf", type=float, default=0.4,
                        help="Confidence threshold 0-1 (higher = fewer, more certain detections)")
    parser.add_argument("--out", type=str, default="detection_output.jpg",
                        help="Where to save the annotated image (image mode only)")
    args = parser.parse_args()

    if not Path(args.weights).exists():
        raise FileNotFoundError(
            f"Weights not found: {args.weights}\n"
            "Train first with train.py, then copy best.pt to ai-service/weights/")

    model = YOLO(args.weights)      # loads the network into memory (slow step, done once)

    if args.source.lower().endswith(IMAGE_EXTENSIONS):
        run_on_image(model, args.source, args.conf, args.out)
    else:
        run_on_stream(model, args.source, args.conf)


if __name__ == "__main__":
    main()
