# services/grouping_service/grouping.py
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import numpy as np
from sklearn.cluster import DBSCAN
import cv2

# Singleton to hold model
class FeatureExtractor:
    def __init__(self):
        print("Loading ResNet50...")
        # Weights='DEFAULT' downloads ImageNet weights.
        self.model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
        
        # Remove the classification layer (fc) to get raw features (2048-dim)
        self.model = nn.Sequential(*list(self.model.children())[:-1])
        self.model.eval()
        
        self.preprocess = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                 std=[0.229, 0.224, 0.225]),
        ])
        print("ResNet50 Loaded.")

    def extract(self, img_bgr_crop):
        try:
            # Convert BGR (OpenCV) to RGB (PIL)
            img_rgb = cv2.cvtColor(img_bgr_crop, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(img_rgb)
            
            # Preprocessing
            input_tensor = self.preprocess(pil_img)
            input_batch = input_tensor.unsqueeze(0) # 1, 3, 224, 224

            # Inference
            with torch.no_grad():
                features = self.model(input_batch)
            
            return features.flatten().numpy()
        except Exception as e:
            print(f"Extraction error: {e}")
            return np.zeros(2048)

extractor = FeatureExtractor()

def group_detections(img, detections, eps=0.2, min_samples=1):
    
    if not detections:
        return []

    # 1. Extract Features
    features_list = []
    valid_indices = []
    
    h_img, w_img = img.shape[:2]

    for idx, d in enumerate(detections):
        bbox = d.get("bbox")
        x1, y1, x2, y2 = map(int, bbox)
        
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w_img, x2), min(h_img, y2)
        
        if x2 <= x1 or y2 <= y1:
            continue

        roi = img[y1:y2, x1:x2]
        
        # Get embedding
        emb = extractor.extract(roi)
        features_list.append(emb)
        valid_indices.append(idx)

    if not features_list:
        return []

    # Normalize features for Cosine Similarity equivalent in Euclidean space
    # (DBSCAN uses euclidean by default, on normalized vectors Euclidean distance is proportional to Cosine distance)
    # Actually, let's just use metric='cosine' with DBSCAN.
    
    X = np.array(features_list)
    
    # 2. Clustering with DBSCAN
    # metric='cosine': 0=identical, 2=opposite.
    # eps=0.15: reasonably strict for "same brand/variant"
    db = DBSCAN(eps=0.15, min_samples=min_samples, metric='cosine').fit(X)
    labels = db.labels_

    # 3. Build Groups
    groups_map = {}
    for i, label in enumerate(labels):
        # noise points are labeled -1, but with min_samples=1 everyone should be in a group
        if label == -1: 
             label = 1000 + i # unique values to noise
             
        original_idx = valid_indices[i]
        groups_map.setdefault(int(label), []).append(original_idx)

    group_list = []
    for _, members in groups_map.items():
        group_id = min(members)
        group_list.append({"id": group_id, "members": members})
        
    return group_list
