import os
# Force PyTorch to disable the strict weights-only loading security check
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"

import shutil
from ultralytics import YOLO

# ---------------------------------------------------------------------------
# 1. POINT TO YOUR LOCAL DATASET FOLDER
# ---------------------------------------------------------------------------
DATASET_DIR = "dataset/" 
data_yaml_path = os.path.join(DATASET_DIR, "data.yaml")

if not os.path.exists(data_yaml_path):
    raise FileNotFoundError(
        f"Could not find data.yaml at {data_yaml_path}. "
        "Make sure DATASET_DIR points to the extracted dataset folder."
    )

print(f"Using dataset config: {data_yaml_path}")

# ---------------------------------------------------------------------------
# 2. FINE-TUNE YOLOv8
# ---------------------------------------------------------------------------
BASE_MODEL = "yolov8n.pt"

# Initialize model
model = YOLO(BASE_MODEL)

# Start training
# NOTE: device='cpu' is set here because no NVIDIA GPU was detected.
# If you eventually set up CUDA, change this back to '0'.
results = model.train(
    data=data_yaml_path,
    epochs=100,
    imgsz=640,
    batch=16,
    patience=20,
    name="license_plate_finetune",
    project="runs/train",
    device='cpu', 
    workers=4,
    optimizer="auto",
    lr0=0.01,
    augment=True,
    plots=True,
    save=True,
)

# ---------------------------------------------------------------------------
# 3. SAVE BEST WEIGHTS AS fine.pt
# ---------------------------------------------------------------------------
best_weights_path = os.path.join(
    "runs", "train", "license_plate_finetune", "weights", "best.pt"
)

output_path = "models/best.pt"
if os.path.exists(best_weights_path):
    shutil.copy(best_weights_path, output_path)
    print(f"\nFine-tuned model saved as: {os.path.abspath(output_path)}")
else:
    print("\nTraining did not produce a best.pt file.")

# ---------------------------------------------------------------------------
# 4. OPTIONAL VALIDATION
# ---------------------------------------------------------------------------
if os.path.exists(output_path):
    fine_model = YOLO(output_path)
    metrics = fine_model.val(data=data_yaml_path, split="test")
    print(metrics)