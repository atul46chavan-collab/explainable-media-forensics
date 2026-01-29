import os
import sys
import joblib

# Add services to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, 'services'))

from classifier import ForensicClassifier

def predict_image(image_path, model):
    """Legacy wrapper for predict_image."""
    result = ForensicClassifier.predict(image_path, model)
    if result:
        return result['prediction'], result['confidence']
    return None, None

def predict_image_with_explanation(image_path, model):
    """Legacy wrapper for predict_image_with_explanation."""
    result = ForensicClassifier.predict(image_path, model)
    if result:
        return result['prediction'], result['confidence'], result['features'], result['explanation']
    return None, None, None, None

if __name__ == "__main__":
    # Interactive mode
    if len(sys.argv) < 2:
        print("Usage: python predict_image.py <image_path>")
        sys.exit(1)
        
    model_path = os.path.join(BASE_DIR, "backend", "forensic_model.pkl")
    if not os.path.exists(model_path):
        model_path = os.path.join(BASE_DIR, "training", "forensic_model.pkl")
        
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        sys.exit(1)
        
    model = joblib.load(model_path)
    img_path = sys.argv[1]
    
    pred, conf, feat, expl = predict_image_with_explanation(img_path, model)
    if pred is not None:
        label = "FAKE" if pred == 1 else "REAL"
        print(f"Prediction: {label} ({max(conf)*100:.2f}%)")
        print(f"Reasoning: {expl['forensic_reasoning']['confidence_description']}")
