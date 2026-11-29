import os
import sys
sys.path.insert(0, r"C:\agrofield")

from backend.app.ai.predictor import CropDiseasePredictor

predictor = CropDiseasePredictor()
print(f"Threshold: {predictor.confidence_threshold}")
print()

data_dir = r"C:\agrofield\backend\data"
test_classes = [
    "Tomato___Late_blight",
    "Tomato___Early_blight",
    "Potato___Early_blight",
    "Rice___Brown_spot",
    "Corn___healthy",
]

for class_name in test_classes:
    class_dir = os.path.join(data_dir, class_name)
    images = [f for f in os.listdir(class_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    if not images:
        continue
    img_path = os.path.join(class_dir, images[0])
    result = predictor.predict(img_path)
    print(f"{class_name:<35} | {result['possible_issue']:<25} | Conf: {result['confidence']}")
