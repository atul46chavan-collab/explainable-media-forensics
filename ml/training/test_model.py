#!/usr/bin/env python3
"""
Quick test script for the prediction model
"""
import sys
import os

# Add training directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from predict_image import predict_image, MODEL_PATH
import joblib

# Load model
if not os.path.exists(MODEL_PATH):
    print(f"❌ Model not found at {MODEL_PATH}")
    sys.exit(1)

model = joblib.load(MODEL_PATH)
print("✅ Model loaded successfully\n")

# Test on multiple images
test_images = [
    "../archive/test/FAKE/1000.jpg",
    "../archive/test/REAL/0000.jpg",
    "dataset/val/fake/1000.jpg",
    "dataset/val/real/0000.jpg"
]

print("="*70)
print("FORENSIC MODEL PREDICTION TEST")
print("="*70)

for img_path in test_images:
    full_path = os.path.join(os.path.dirname(__file__), img_path)
    
    if not os.path.exists(full_path):
        print(f"\n❌ Image not found: {img_path}")
        continue
    
    prediction, confidence = predict_image(full_path, model)
    
    if prediction is not None:
        label = "🔴 FAKE" if prediction == 1 else "🟢 REAL"
        print(f"\nImage: {img_path}")
        print(f"Prediction: {label}")
        print(f"  - REAL confidence: {confidence[0]*100:.2f}%")
        print(f"  - FAKE confidence: {confidence[1]*100:.2f}%")

print("\n" + "="*70)
