"""
Forensic Report Generator

Generates structured JSON reports of forensic analysis including:
- Media metadata
- Feature values
- Predictions and confidence
- Explainable forensic reasoning
"""

import json
import os
import cv2
import numpy as np
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class ForensicReportGenerator:
    """Generate comprehensive forensic analysis reports."""
    
    @staticmethod
    def get_image_metadata(image_path: str) -> Dict[str, Any]:
        """Extract metadata from an image."""
        if not os.path.exists(image_path):
            return {}
        
        img = cv2.imread(image_path)
        if img is None:
            return {}
        
        file_stat = os.stat(image_path)
        
        return {
            "filename": os.path.basename(image_path),
            "filepath": os.path.abspath(image_path),
            "filesize_bytes": file_stat.st_size,
            "filesize_mb": round(file_stat.st_size / (1024 * 1024), 2),
            "modified_date": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
            "dimensions": {
                "height": img.shape[0],
                "width": img.shape[1],
                "channels": img.shape[2] if len(img.shape) > 2 else 1
            }
        }
    
    @staticmethod
    def get_video_metadata(video_path: str) -> Dict[str, Any]:
        """Extract metadata from a video."""
        if not os.path.exists(video_path):
            return {}
        
        cap = cv2.VideoCapture(video_path)
        
        metadata = {
            "filename": os.path.basename(video_path),
            "filepath": os.path.abspath(video_path),
            "filesize_mb": round(os.path.getsize(video_path) / (1024 * 1024), 2),
            "modified_date": datetime.fromtimestamp(os.path.getmtime(video_path)).isoformat()
        }
        
        if cap.isOpened():
            metadata.update({
                "fps": cap.get(cv2.CAP_PROP_FPS),
                "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "duration_seconds": cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
            })
            cap.release()
        
        return metadata
    
    @staticmethod
    def create_image_report(
        image_path: str,
        prediction: int,
        confidence: np.ndarray,
        features: np.ndarray,
        feature_importance: np.ndarray,
        explanation: Dict,
        model_info: Dict = None
    ) -> Dict[str, Any]:
        """
        Create comprehensive forensic report for image analysis.
        
        Args:
            image_path: Path to analyzed image
            prediction: Model prediction (0=REAL, 1=FAKE)
            confidence: Confidence scores [p_real, p_fake]
            features: Extracted feature vector
            feature_importance: Feature importance from model
            explanation: Explanation dict from ForensicExplainer
            model_info: Optional model metadata
            
        Returns:
            Dictionary containing complete forensic report
        """
        
        label = "FAKE" if prediction == 1 else "REAL"
        
        report = {
            "report_metadata": {
                "report_type": "image_forensic_analysis",
                "timestamp": datetime.now().isoformat(),
                "analyzer_version": "1.0",
                "analysis_framework": "Classical ML (RandomForest)",
                "total_features": len(features)
            },
            "media_information": ForensicReportGenerator.get_image_metadata(image_path),
            "forensic_analysis": {
                "prediction": label,
                "confidence": {
                    "real_score": float(confidence[0]),
                    "fake_score": float(confidence[1]),
                    "decision_confidence": float(max(confidence))
                },
                "explanation": explanation
            },
            "feature_analysis": {
                "total_features": len(features),
                "feature_vector": features if isinstance(features, list) else features.tolist(),
                "feature_importance": feature_importance.tolist() if hasattr(feature_importance, 'tolist') else list(feature_importance),
                "feature_names": [
                    "Edge Density", "Edge Variance",
                    "Laplacian Variance", "LBP_1", "LBP_2", "LBP_3", "LBP_4", 
                    "LBP_5", "LBP_6", "LBP_7", "LBP_8", "LBP_9", "LBP_10",
                    "Mean Intensity", "Std Intensity", "Intensity Range",
                    "FFT Energy", "HOG_1", "HOG_2", "HOG_3", "HOG_4", 
                    "HOG_5", "HOG_6", "HOG_7", "HOG_8", "HOG_9"
                ]
            },
            "model_information": model_info or {
                "model_type": "RandomForestClassifier",
                "n_estimators": 200,
                "random_state": 42
            }
        }
        
        return report
    
    @staticmethod
    def create_video_report(
        video_path: str,
        frame_results: Dict[int, Dict],
        aggregated_prediction: int,
        aggregated_confidence: np.ndarray,
        explanation: Dict
    ) -> Dict[str, Any]:
        """
        Create comprehensive forensic report for video analysis.
        
        Args:
            video_path: Path to analyzed video
            frame_results: Dictionary mapping frame_number -> analysis result
            aggregated_prediction: Aggregated prediction (0=REAL, 1=FAKE)
            aggregated_confidence: Aggregated confidence scores
            explanation: Explanation dict from ForensicExplainer
            
        Returns:
            Dictionary containing complete video forensic report
        """
        
        label = "FAKE" if aggregated_prediction == 1 else "REAL"
        
        # Analyze frame-level predictions
        frame_numbers = sorted(frame_results.keys())
        fake_frames = sum(1 for f in frame_numbers if frame_results[f]['prediction'] == 1)
        real_frames = len(frame_numbers) - fake_frames
        
        report = {
            "report_metadata": {
                "report_type": "video_forensic_analysis",
                "timestamp": datetime.now().isoformat(),
                "analyzer_version": "1.0",
                "analysis_framework": "Classical ML (RandomForest)",
                "frames_analyzed": len(frame_numbers)
            },
            "media_information": ForensicReportGenerator.get_video_metadata(video_path),
            "forensic_analysis": {
                "aggregated_prediction": label,
                "aggregated_confidence": {
                    "real_score": float(aggregated_confidence[0]),
                    "fake_score": float(aggregated_confidence[1]),
                    "decision_confidence": float(max(aggregated_confidence))
                },
                "frame_statistics": {
                    "total_frames_analyzed": len(frame_numbers),
                    "frames_predicted_real": int(real_frames),
                    "frames_predicted_fake": int(fake_frames),
                    "percentage_fake": round((fake_frames / len(frame_numbers) * 100) if frame_numbers else 0, 2)
                },
                "explanation": explanation
            },
            "frame_results": {
                str(frame_num): {
                    "prediction": "FAKE" if frame_results[frame_num]['prediction'] == 1 else "REAL",
                    "confidence": {
                        "real_score": float(frame_results[frame_num]['confidence'][0]),
                        "fake_score": float(frame_results[frame_num]['confidence'][1])
                    }
                }
                for frame_num in frame_numbers
            }
        }
        
        return report
    
    @staticmethod
    def save_report_json(report: Dict, output_path: str) -> str:
        """
        Save report as JSON file.
        
        Args:
            report: Report dictionary
            output_path: Path to save JSON report
            
        Returns:
            Path to saved report
        """
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return output_path
    
    @staticmethod
    def save_report_txt(report: Dict, output_path: str) -> str:
        """
        Save report as human-readable text file.
        
        Args:
            report: Report dictionary
            output_path: Path to save text report
            
        Returns:
            Path to saved report
        """
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write("=" * 70 + "\n")
            f.write("FORENSIC ANALYSIS REPORT\n")
            f.write("=" * 70 + "\n\n")
            
            # Report metadata
            f.write(f"Generated: {report['report_metadata']['timestamp']}\n")
            f.write(f"Report Type: {report['report_metadata']['report_type']}\n\n")
            
            # Media information
            f.write("MEDIA INFORMATION\n")
            f.write("-" * 70 + "\n")
            media = report['media_information']
            f.write(f"Filename: {media.get('filename', 'N/A')}\n")
            f.write(f"File Size: {media.get('filesize_mb', 'N/A')} MB\n")
            if 'dimensions' in media:
                dim = media['dimensions']
                f.write(f"Dimensions: {dim['width']}x{dim['height']} ({dim['channels']} channels)\n")
            f.write(f"Modified Date: {media.get('modified_date', 'N/A')}\n\n")
            
            # Forensic analysis
            f.write("FORENSIC ANALYSIS RESULTS\n")
            f.write("-" * 70 + "\n")
            analysis = report['forensic_analysis']
            f.write(f"Prediction: {analysis['prediction']}\n")
            f.write(f"Confidence: {analysis['prediction']} "
                   f"({analysis['confidence']['decision_confidence']:.2%})\n\n")
            
            # Explanation
            if 'explanation' in analysis:
                exp = analysis['explanation']
                f.write("EXPLANATION\n")
                f.write("-" * 70 + "\n")
                f.write(f"Confidence Level: {exp['forensic_reasoning']['confidence_level'].upper()}\n")
                f.write(f"Description: {exp['forensic_reasoning']['confidence_description']}\n\n")
                
                f.write("Contributing Factors:\n")
                for i, factor in enumerate(exp['forensic_reasoning']['contributing_factors'], 1):
                    f.write(f"  {i}. {factor}\n")
                
                f.write("\nTop Contributing Features:\n")
                for feature in exp.get('top_contributing_features', [])[:5]:
                    f.write(f"  - {feature['name']}: {feature['value']:.4f} "
                           f"(importance: {feature['importance']:.4f})\n")
            
            f.write("\n" + "=" * 70 + "\n")
        
        return output_path
