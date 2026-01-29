"""
Test the report generation system
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import joblib
import numpy as np
from predict_image import predict_image_with_explanation
from report_generator import ForensicReportGenerator

# Load model and analyze image
model = joblib.load('forensic_model.pkl')
image_path = 'dataset/val/fake/1000.jpg'

print("\n" + "="*70)
print("REPORT GENERATOR TEST")
print("="*70)

# Get analysis
pred, conf, feat, exp = predict_image_with_explanation(image_path, model)
feature_importance = model.feature_importances_

# Create report
print("\n📝 Creating forensic report...")
report = ForensicReportGenerator.create_image_report(
    image_path, pred, conf, feat, feature_importance, exp
)

print(f"   ✓ Report created")

# Save report
output_dir = "../outputs/test_reports"
os.makedirs(output_dir, exist_ok=True)

json_path = ForensicReportGenerator.save_report_json(report, f"{output_dir}/test_report.json")
txt_path = ForensicReportGenerator.save_report_txt(report, f"{output_dir}/test_report.txt")

print(f"\n✅ Reports saved successfully:")
print(f"   JSON: {json_path}")
print(f"   TXT:  {txt_path}")

# Display summary
print(f"\n📊 Report Summary:")
print(f"   Prediction: {report['forensic_analysis']['prediction']}")
print(f"   Confidence: {report['forensic_analysis']['confidence']['decision_confidence']:.2%}")
print(f"   Features Extracted: {report['feature_analysis']['total_features']}")
print(f"   File Size: {report['media_information'].get('filesize_mb', 'N/A')} MB")

print("\n" + "="*70)
print("✅ REPORT GENERATION TEST COMPLETE")
print("="*70)
