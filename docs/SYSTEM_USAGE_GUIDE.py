"""
Explainable Media Forensics System - Complete Implementation Guide

This module demonstrates how to use all components of the forensic analysis system.
"""

# Example 1: Basic Image Analysis with Explanation
def example_image_analysis():
    """Example: Analyze a single image with forensic explanation."""
    import os
    import joblib
    from training.predict_image import predict_image_with_explanation
    
    model_path = "training/forensic_model.pkl"
    image_path = "path/to/image.jpg"
    
    # Load model
    model = joblib.load(model_path)
    
    # Analyze image
    prediction, confidence, features, explanation = predict_image_with_explanation(image_path, model)
    
    print(f"Prediction: {'FAKE' if prediction == 1 else 'REAL'}")
    print(f"Confidence: {max(confidence)*100:.2f}%")
    print(f"\nForensic Reasoning: {explanation['forensic_reasoning']['contributing_factors']}")


# Example 2: Generate Forensic Report
def example_generate_report():
    """Example: Generate and save forensic analysis report."""
    import joblib
    import numpy as np
    from training.predict_image import predict_image_with_explanation
    from training.report_generator import ForensicReportGenerator
    
    model_path = "training/forensic_model.pkl"
    image_path = "path/to/image.jpg"
    output_dir = "outputs/reports"
    
    # Load model and analyze
    model = joblib.load(model_path)
    prediction, confidence, features, explanation = predict_image_with_explanation(image_path, model)
    
    # Create report
    feature_importance = model.feature_importances_
    report = ForensicReportGenerator.create_image_report(
        image_path, prediction, confidence, features, feature_importance, explanation
    )
    
    # Save report
    json_path = ForensicReportGenerator.save_report_json(report, f"{output_dir}/report.json")
    txt_path = ForensicReportGenerator.save_report_txt(report, f"{output_dir}/report.txt")
    
    print(f"✅ Reports saved:")
    print(f"   JSON: {json_path}")
    print(f"   TXT:  {txt_path}")


# Example 3: Analyze Video
def example_video_analysis():
    """Example: Analyze a video file frame-by-frame."""
    from training.video_analyzer import VideoForensicAnalyzer
    
    model_path = "training/forensic_model.pkl"
    video_path = "path/to/video.mp4"
    output_dir = "outputs/video_analysis"
    
    # Initialize analyzer
    analyzer = VideoForensicAnalyzer(model_path)
    
    # Analyze video
    result = analyzer.analyze_video(video_path, frame_interval=5, save_frames_dir=f"{output_dir}/frames")
    
    # Generate report
    report = analyzer.generate_report(result, output_dir)
    
    print(f"Video Analysis Complete!")
    print(f"Prediction: {result['aggregated_prediction']}")
    print(f"Frames Analyzed: {result['frames_analyzed']}")


# Example 4: Real-time Webcam Analysis
def example_realtime_webcam():
    """Example: Real-time forensic analysis from webcam."""
    from services.realtime_analyzer import RealtimeForensicAnalyzer
    
    model_path = "training/forensic_model.pkl"
    
    # Initialize analyzer
    analyzer = RealtimeForensicAnalyzer(model_path, buffer_size=10)
    
    # Run webcam analysis (Press 'q' to quit)
    analyzer.run_webcam_analysis(camera_id=0, process_every_n_frames=2)


# Example 5: Use Flask API
def example_flask_api():
    """Example: Use the Flask API for analysis."""
    import requests
    
    # Start Flask server: python backend/forensic_api.py
    # Then use:
    
    # Analyze image
    with open("path/to/image.jpg", "rb") as f:
        files = {'image': f}
        response = requests.post(
            "http://localhost:5000/analyze-image",
            files=files,
            data={"save_report": "true"}
        )
    
    print(response.json())
    
    # Analyze video
    with open("path/to/video.mp4", "rb") as f:
        files = {'video': f}
        response = requests.post(
            "http://localhost:5000/analyze-video",
            files=files,
            data={"frame_interval": 5, "save_report": "true"}
        )
    
    print(response.json())


# Example 6: Extract and Analyze Features Directly
def example_feature_extraction():
    """Example: Extract forensic features directly."""
    import numpy as np
    from training.predict_image import extract_forensic_features
    from training.explainability import ForensicExplainer
    
    image_path = "path/to/image.jpg"
    
    # Extract features
    features = extract_forensic_features(image_path)
    print(f"Extracted {len(features)} forensic features")
    
    # Feature names
    feature_names = [
        "Edge Density", "Edge Variance",
        "Laplacian Variance", "LBP_1", "LBP_2", "LBP_3", "LBP_4", 
        "LBP_5", "LBP_6", "LBP_7", "LBP_8", "LBP_9", "LBP_10",
        "Mean Intensity", "Std Intensity", "Intensity Range",
        "FFT Energy", "HOG_1", "HOG_2", "HOG_3", "HOG_4", 
        "HOG_5", "HOG_6", "HOG_7", "HOG_8", "HOG_9"
    ]
    
    for name, value in zip(feature_names, features):
        print(f"  {name}: {value:.4f}")


if __name__ == "__main__":
    print("Forensic Analysis System - Usage Examples")
    print("\nTo run examples, uncomment the desired function below and execute:")
    print("\nAvailable examples:")
    print("  1. example_image_analysis()      - Basic image analysis")
    print("  2. example_generate_report()     - Generate forensic report")
    print("  3. example_video_analysis()      - Analyze video file")
    print("  4. example_realtime_webcam()     - Real-time webcam analysis")
    print("  5. example_flask_api()           - Use Flask API")
    print("  6. example_feature_extraction()  - Extract and view features")
