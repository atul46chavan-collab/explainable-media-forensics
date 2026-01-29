"""
Video Analysis Module

Analyzes videos by extracting frames at regular intervals,
running forensic analysis on each frame, and aggregating results
into a final video-level decision.
"""

import cv2
import numpy as np
import os
import time
from typing import Dict, Tuple, List
import joblib

# Add current dir to path for imports
import sys
from pathlib import Path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from classifier import ForensicClassifier
from heatmap_service import HeatmapService
from explainability import ForensicExplainer
from report_generator import ForensicReportGenerator


class VideoForensicAnalyzer:
    """Analyzes videos for authenticity using frame-level forensic analysis."""
    
    @staticmethod
    def analyze_video(
        video_path: str,
        model,
        output_base_dir: str,
        frame_interval_seconds: float = 1.0
    ) -> Dict:
        """
        Perform comprehensive forensic analysis on video.
        
        Args:
            video_path: Path to video file
            model: Loaded forensic model
            output_base_dir: Directory to save heatmap frames
            frame_interval_seconds: Interval between analyzed frames in seconds
            
        Returns:
            Dictionary containing frame-level and aggregated results
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found at {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0: fps = 30 # Fallback
        
        frame_interval = int(fps * frame_interval_seconds)
        if frame_interval < 1: frame_interval = 1
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps
        
        print(f"📹 Analyzing video: {os.path.basename(video_path)} ({duration:.2f}s, {fps} FPS)")
        
        video_id = os.path.splitext(os.path.basename(video_path))[0]
        video_output_dir = os.path.join(output_base_dir, video_id)
        os.makedirs(video_output_dir, exist_ok=True)
        
        frame_results = {}
        all_features = []
        preview_heatmap_frames = []
        
        frame_idx = 0
        analyzed_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_idx % frame_interval == 0:
                timestamp = frame_idx / fps
                
                # Save frame temporarily for analysis
                temp_frame_path = os.path.join(video_output_dir, f"temp_frame.jpg")
                cv2.imwrite(temp_frame_path, frame)
                
                # Reuse existing image analysis pipeline
                result = ForensicClassifier.predict(temp_frame_path, model)
                
                if result:
                    prediction = result['prediction']
                    confidence = result['confidence']
                    features = result['features']
                    
                    frame_results[frame_idx] = {
                        'timestamp': round(timestamp, 2),
                        'prediction': prediction,
                        'confidence': confidence,
                        'prediction_label': "FAKE" if prediction == 1 else "REAL"
                    }
                    all_features.append(features)
                    
                    # Generate heatmap for preview (e.g., every 3rd analyzed frame or if FAKE)
                    if analyzed_count % 3 == 0 or prediction == 1:
                        heatmap_filename = f"heatmap_frame_{frame_idx}.jpg"
                        heatmap_path = os.path.join(video_output_dir, heatmap_filename)
                        HeatmapService.generate_heatmap(temp_frame_path, heatmap_path)
                        preview_heatmap_frames.append({
                            'timestamp': round(timestamp, 2),
                            'heatmap_url': f"/uploads/videos/{video_id}/{heatmap_filename}"
                        })
                    
                    analyzed_count += 1
                
                if os.path.exists(temp_frame_path):
                    os.remove(temp_frame_path)
            
            frame_idx += 1
            
        cap.release()
        
        # Aggregate results
        aggregated_prediction, aggregated_confidence = VideoForensicAnalyzer._aggregate_results(frame_results)
        
        # Generate explanation for aggregated result
        aggregated_features = np.mean(all_features, axis=0) if all_features else None
        feature_importance = getattr(model, 'feature_importances_', np.zeros(len(all_features[0]) if all_features else 0))
        
        explanation = ForensicExplainer.explain_features(
            aggregated_features,
            feature_importance,
            aggregated_prediction,
            aggregated_confidence
        ) if aggregated_features is not None else {}
        
        # Suspicious timestamps
        suspicious_timestamps = [
            {'timestamp': float(f['timestamp']), 'confidence': float(f['confidence'][1])}
            for f in frame_results.values() if f['prediction'] == 1
        ]
        
        report = ForensicReportGenerator.create_video_report(
            video_path,
            frame_results,
            aggregated_prediction,
            aggregated_confidence,
            explanation
        )
        
        return {
            'video_verdict': "FAKE" if aggregated_prediction == 1 else "REAL",
            'confidence': float(aggregated_confidence[aggregated_prediction]),
            'suspicious_timestamps': suspicious_timestamps,
            'preview_heatmap_frames': preview_heatmap_frames[:10], # Limit preview
            'frames_analyzed': analyzed_count,
            'metadata': {
                'duration': round(duration, 2),
                'fps': round(fps, 2),
                'total_frames': total_frames
            },
            'report_text': ForensicReportGenerator.save_report_txt(report),
            'html_report': ForensicReportGenerator.generate_html_report(report),
            'frame_results': frame_results, # Full detail for DB
            'explanation': explanation
        }
    
    @staticmethod
    def _aggregate_results(frame_results: Dict) -> Tuple[int, np.ndarray]:
        """Aggregate frame-level predictions into video-level decision."""
        if not frame_results:
            return 0, np.array([1.0, 0.0])
        
        predictions = [f['prediction'] for f in frame_results.values()]
        confidences = [f['confidence'] for f in frame_results.values()]
        
        # Voting: if > 30% frames are FAKE, classify as FAKE (conservative for security)
        # Requirement said "Percentage of fake vs real frames"
        fake_count = sum(1 for p in predictions if p == 1)
        fake_ratio = fake_count / len(predictions)
        
        aggregated_prediction = 1 if fake_ratio > 0.3 else 0
        
        # Average confidence across frames
        aggregated_confidence = np.mean(confidences, axis=0)
        
        return int(aggregated_prediction), aggregated_confidence
