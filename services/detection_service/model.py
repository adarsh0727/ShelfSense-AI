# services/detection_service/model.py
from ultralytics import YOLO

class DetectionModel:
    def __init__(self, model_path="yolov8s-world.pt"):
        try:
            self.model = YOLO(model_path)
            # custom classes for retail shelf
            self.model.set_classes(["packet", "bag", "box", "item", "bottle", "can", "product", "food", "pack"])
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None

    def predict(self, img, conf=0.01, iou=0.45):
        if not self.model:
            raise Exception("Model not loaded")
        
        results = self.model(img, conf=conf, iou=iou)
        return results

# Singleton instance
yolo_model = DetectionModel()
