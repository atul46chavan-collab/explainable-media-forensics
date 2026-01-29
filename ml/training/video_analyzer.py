"""
Video Analysis Module

Analyzes videos by extracting frames at regular intervals,
running forensic analysis on each frame, and aggregating results
into a final video-level decision.
"""

import cv2
import numpy as np
import os
from typing import Dict, Tuple, List
import joblib

# Import feature extraction from predict_image
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from predict_image import extract_forensic_features
from explainability import ForensicExplainer
from report_generator import ForensicReportGenerator


class VideoForensicAnalyzer:
    """Analyzes videos for authenticity using frame-level forensic analysis."""
    
    def __init__(self, model_path: str):
        """
        Initialize video analyzer with trained model.
        
        Args:
            model_path: Path to trained forensic_model.pkl
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        self.model = joblib.load(model_path)
        self.model_path = model_path
    
    def extract_frames(
        self,
        video_path: str,
        frame_interval: int = 5
    ) -> Dict[int, np.ndarray]:
        """
        Extract frames from video at regular intervals.
        
        Args:
            video_path: Path to video file
            frame_interval: Extract every nth frame (default: every 5th frame)
            
        Returns:
            Dictionary mapping frame_number -> frame_image
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found at {video_path}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        frames = {}
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_interval == 0:
                frames[frame_count] = frame
            
            frame_count += 1
        
        cap.release()
        return frames
    
    def save_frames(self, frames: Dict[int, np.ndarray], output_dir: str) -> None:
        """Save extracted frames to directory."""
        os.makedirs(output_dir, exist_ok=True)
        for frame_num, frame in frames.items():
            output_path = os.path.join(output_dir, f"frame_{frame_num:06d}.jpg")
            cv2.imwrite(output_path, frame)
    
    def analyze_frame(self, frame: np.ndarray) -> Tuple[int, np.ndarray, np.ndarray]:
        """
        Analyze a single video frame.
        
        Args:
            frame: Video frame as numpy array
            
        Returns:
            tuple: (prediction, confidence, features)
        """
        # Convert frame to temporary file for feature extraction
        temp_path = "/tmp/frame_temp.jpg"
        cv2.imwrite(temp_path, frame)
        
        features = extract_forensic_features(temp_path)
        os.remove(temp_path)
        
        if features is None:
            return None, None, None
        
        features_array = np.array(features).reshape(1, -1)
        prediction = self.model.predict(features_array)[0]
        confidence = self.model.predict_proba(features_array)[0]
        
        return prediction, confidence, features
    
    def analyze_video(
        self,
        video_path: str,
        frame_interval: int = 5,
        save_frames_dir: str = None
    ) -> Dict:
        """
        Perform comprehensive forensic analysis on video.
        
        Args:
            video_path: Path to video file
            frame_interval: Analyze every nth frame
            save_frames_dir: Optional directory to save extracted frames
            
        Returns:
            Dictionary containing frame-level and aggregated results
        """
        print(f"📹 Analyzing video: {os.path.basename(video_path)}")
        
        # Extract frames
        print(f"   Extracting frames (interval: every {frame_interval}th frame)...")
        frames = self.extract_frames(video_path, frame_interval)
        print(f"   ✓ Extracted {len(frames)} frames")
        
        # Save frames if requested
        if save_frames_dir:
            print(f"   Saving frames to {save_frames_dir}...")
            self.save_frames(frames, save_frames_dir)
        
        # Analyze each frame
        print(f"   Analyzing frames...")
        frame_results = {}
        all_features = []
        
        for frame_num in sorted(frames.keys()):
            prediction, confidence, features = self.analyze_frame(frames[frame_num])
            
            if prediction is not None:
                frame_results[frame_num] = {
                    'prediction': int(prediction),
                    'confidence': confidence.copy(),
                    'features': features
                }
                all_features.append(features)
        
        print(f"   ✓ Analyzed {len(frame_results)} frames")
        
        # Aggregate results
        aggregated_prediction, aggregated_confidence = self._aggregate_results(frame_results)
        
        # Generate explanation for aggregated result
        aggregated_features = np.mean(all_features, axis=0) if all_features else None
        feature_importance = self.model.feature_importances_
        
        explanation = ForensicExplainer.explain_features(
            aggregated_features,
            feature_importance,
            aggregated_prediction,
            aggregated_confidence,
            top_k=5
        ) if aggregated_features is not None else None
        
        return {
            'video_path': video_path,
            'frames_analyzed': len(frame_results),
            'aggregated_prediction': aggregated_prediction,
            'aggregated_confidence': aggregated_confidence,
            'frame_results': frame_results,
            'aggregated_features': aggregated_features,
            'explanation': explanation
        }
    
    def _aggregate_results(self, frame_results: Dict) -> Tuple[int, np.ndarray]:
        """
        Aggregate frame-level predictions into video-level decision.
        
        Uses voting mechanism: if majority of frames are FAKE, classify as FAKE.
        Confidence is average across all frames.
        
        Args:
            frame_results: Dictionary mapping frame_number -> analysis result
            
        Returns:
            tuple: (aggregated_prediction, aggregated_confidence)
        """
        if not frame_results:
            return None, None
        
        predictions = [f['prediction'] for f in frame_results.values()]
        confidences = [f['confidence'] for f in frame_results.values()]
        
        # Voting: if >50% frames are FAKE, classify as FAKE
        fake_count = sum(1 for p in predictions if p == 1)
        aggregated_prediction = 1 if fake_count > len(predictions) / 2 else 0
        
        # Average confidence across frames
        aggregated_confidence = np.mean(confidences, axis=0)
        
        return int(aggregated_prediction), aggregated_confidence
    
    def generate_report(self, analysis_result: Dict, output_dir: str = None) -> Dict:
        """Generate forensic report for video analysis."""
        report = ForensicReportGenerator.create_video_report(
            analysis_result['video_path'],
            analysis_result['frame_results'],
            analysis_result['aggregated_prediction'],
            analysis_result['aggregated_confidence'],
            analysis_result['explanation']
        )
        
        # Save report
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            json_path = os.path.join(output_dir, "video_forensic_report.json")
            txt_path = os.path.join(output_dir, "video_forensic_report.txt")
            
            ForensicReportGenerator.save_report_json(report, json_path)
            ForensicReportGenerator.save_report_txt(report, txt_path)
            
            print(f"\n✅ Reports saved:")
            print(f"   JSON: {json_path}")
            print(f"   TXT:  {txt_path}")
        
        return report


def main():
    """Example usage of video forensic analyzer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze video for AI-generated content")
    parser.add_argument("video_path", help="Path to video file")
    parser.add_argument("--model", default="forensic_model.pkl", help="Path to trained model")
    parser.add_argument("--interval", type=int, default=5, help="Frame interval (analyze every nth frame)")
    parser.add_argument("--output", help="Output directory for frames and reports")
    parser.add_argument("--save-frames", action="store_true", help="Save extracted frames")
    
    args = parser.parse_args()
    
    # Initialize analyzer
    analyzer = VideoForensicAnalyzer(args.model)
    
    # Analyze video
    frames_dir = os.path.join(args.output, "frames") if args.output and args.save_frames else None
    result = analyzer.analyze_video(
        args.video_path,
        frame_interval=args.interval,
        save_frames_dir=frames_dir
    )
    
    # Generate report
    report = analyzer.generate_report(result, args.output)
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"VIDEO ANALYSIS SUMMARY")
    print(f"{'='*70}")
    print(f"Video: {os.path.basename(result['video_path'])}")
    print(f"Frames Analyzed: {result['frames_analyzed']}")
    print(f"Prediction: {'FAKE' if result['aggregated_prediction'] == 1 else 'REAL'}")
    print(f"Confidence: {max(result['aggregated_confidence']):.2%}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
