import os
import sys
import joblib
import numpy as np

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, 'services'))

from classifier import ForensicClassifier

def test_classifier():
    model_path = os.path.join(BASE_DIR, "backend", "forensic_model.pkl")
    if not os.path.exists(model_path):
        model_path = os.path.join(BASE_DIR, "training", "forensic_model.pkl")
    
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return
        
    model = joblib.load(model_path)
    
    # Use any sample image from archive if available
    real_dir = os.path.join(BASE_DIR, "archive/train/REAL")
    if os.path.exists(real_dir) and os.listdir(real_dir):
        sample_img = os.path.join(real_dir, os.listdir(real_dir)[0])
        print(f"Testing with image: {sample_img}")
        try:
            result = ForensicClassifier.predict(sample_img, model)
            print("Successfully predicted!")
            print(f"Result keys: {result.keys()}")
            print(f"Prediction: {result['prediction']}")
        except Exception as e:
            import traceback
            traceback.print_exc()
    else:
        print("No sample images found to test.")

if __name__ == "__main__":
    test_classifier()
