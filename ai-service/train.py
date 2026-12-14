"""
AgriSarthi AI - Crop Disease Detection: TRAINING script
--------------------------------------------------------
What this does (big picture):
    1. Loads a small pre-trained YOLOv8 model (it already knows general shapes).
    2. Shows it YOUR labelled leaf photos again and again (each pass = 1 epoch).
    3. Measures accuracy on the validation photos (mAP).
    4. Saves the best weights  ->  runs/train/<name>/weights/best.pt
    5. Exports an ONNX copy (useful for deployment on other devices).

Usage (run from anywhere):
    python train.py --epochs 100 --imgsz 640 --batch 16
    python train.py --epochs 5 --batch 4 --device cpu      # quick test, no GPU

After training, copy best.pt into  ai-service/weights/best.pt
"""

import argparse
import os
from pathlib import Path

from ultralytics import YOLO

# The folder this file lives in (ai-service/). Using it makes the script work
# no matter which folder you launch it from.
BASE_DIR = Path(__file__).resolve().parent


def main():
    # ---- 1. Read command-line options --------------------------------
    # argparse turns "python train.py --epochs 50" into args.epochs == 50.
    parser = argparse.ArgumentParser(description="Train YOLOv8 for crop disease detection")
    parser.add_argument("--data", type=str, default="data.yaml", help="Dataset yaml file")
    parser.add_argument("--model", type=str, default="yolov8n.pt",
                        help="Starting model. n=nano(fast) s=small m=medium; downloaded automatically")
    parser.add_argument("--epochs", type=int, default=100, help="How many passes over the training set")
    parser.add_argument("--imgsz", type=int, default=640, help="Images are resized to imgsz x imgsz")
    parser.add_argument("--batch", type=int, default=16, help="Images processed at once (lower if out of memory)")
    parser.add_argument("--device", type=str, default=None,
                        help="'cpu', '0' (first GPU) ... default: auto-detect")
    parser.add_argument("--patience", type=int, default=30,
                        help="Stop early if no improvement for this many epochs")
    parser.add_argument("--project", type=str, default="runs/train", help="Output folder")
    parser.add_argument("--name", type=str, default="agrisarthi_crop_disease", help="Run name")
    args = parser.parse_args()

    # data.yaml uses relative paths ("./data"), so work from ai-service/.
    os.chdir(BASE_DIR)

    if not Path(args.data).exists():
        raise FileNotFoundError(f"Dataset config not found: {args.data}")

    # ---- 2. Load the starting model ----------------------------------
    model = YOLO(args.model)

    # ---- 3. Train ------------------------------------------------------
    # .train() runs the whole loop: forward pass -> loss -> backward pass
    # -> update weights, for every batch of every epoch.
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=args.patience,
        project=args.project,
        name=args.name,
    )

    # ---- 4. Validate -----------------------------------------------------
    # mAP = "mean Average Precision": how well boxes + classes match the labels.
    # mAP50 is lenient (box overlap >= 50%); mAP50-95 is stricter, so lower.
    metrics = model.val()
    print(f"\nFinal mAP50-95: {metrics.box.map:.3f}")
    print(f"Final mAP50:    {metrics.box.map50:.3f}")

    # ---- 5. Export ---------------------------------------------------------
    # ONNX is a portable format that many runtimes understand.
    model.export(format="onnx")

    # results.save_dir is the REAL output folder (YOLO adds a number like
    # "agrisarthi_crop_disease2" if the folder already exists).
    print(f"\nTraining complete. Best weights: {results.save_dir}/weights/best.pt")
    print("Copy that file to ai-service/weights/best.pt to use it with detect.py and server.py")


if __name__ == "__main__":
    main()
