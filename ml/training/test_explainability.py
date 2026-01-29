"""
Quick test of the complete explainability system
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import joblib
from predict_image import predict_image_with_explanation

# Load model and test
model = joblib.load('forensic_model.pkl')
image_path = 'dataset/val/fake/1000.jpg'

print("\n" + "="*70)
print("COMPLETE SYSTEM TEST - EXPLAINABILITY MODULE")
print("="*70)

pred, conf, feat, exp = predict_image_with_explanation(image_path, model)

print(f"\n📊 PREDICTION RESULT")
print(f"Label: {'FAKE' if pred == 1 else 'REAL'}")
print(f"Confidence: {max(conf)*100:.2f}%")
print(f"REAL Score: {conf[0]*100:.2f}% | FAKE Score: {conf[1]*100:.2f}%")

print(f"\n🔍 FORENSIC EXPLANATION")
print(f"Confidence Level: {exp['forensic_reasoning']['confidence_level'].upper()}")
print(f"Description: {exp['forensic_reasoning']['confidence_description']}")

print(f"\n📈 Contributing Forensic Factors:")
for i, factor in enumerate(exp['forensic_reasoning']['contributing_factors'], 1):
    print(f"  {i}. {factor}")

print(f"\n⭐ Top 3 Contributing Features:")
for feat_info in exp['top_contributing_features'][:3]:
    print(f"  - {feat_info['name']}: {feat_info['value']:.4f}")
    print(f"    └─ Importance: {feat_info['importance']:.4f} | Group: {feat_info['group']}")

print(f"\n✅ Feature Explanations:")
for explanation in exp['feature_explanations'][:3]:
    print(f"  • {explanation}")

print("\n" + "="*70)
print("✅ EXPLAINABILITY SYSTEM TEST COMPLETE")
print("="*70)
