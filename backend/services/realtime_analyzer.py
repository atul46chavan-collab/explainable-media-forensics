"""
Real-time Webcam Analysis Module (API Optimized)

Provides forensic analysis for base64 frames received from a frontend camera stream.
"""

import cv2
import numpy as np
import os
import base64
import joblib
from typing import Dict, Tuple, Optional

# Add service directory to path for imports
import sys
from pathlib import Path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from classifier import ForensicClassifier
from heatmap_service import HeatmapService

class RealtimeForensicAnalyzer:
    """API-friendly forensic analysis for realtime streams."""
    
    @staticmethod
    def analyze_base64_frame(base64_string: str, model) -> Dict:
        """
        Analyze a single base64-encoded frame.
        
        Args:
            base64_string: Image data in base64 format (with or without prefix)
            model: Loaded forensic model
            
        Returns:
            Dictionary with verdict, confidence, and heatmap
        """
        try:
            # Decode base64
            if "," in base64_string:
                base64_string = base64_string.split(",")[1]
            
            img_data = base64.b64decode(base64_string)
            nparr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return {'success': False, 'error': 'Failed to decode frame'}
            
            # Save frame temporarily for analysis pipeline
            temp_path = "temp_realtime_frame.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Use existing classifier
            result = ForensicClassifier.predict(temp_path, model)
            
            if not result:
                return {'success': False, 'error': 'Analysis failed'}
                
            # Generate heatmap
            heatmap_path = "temp_realtime_heatmap.jpg"
            HeatmapService.generate_heatmap(temp_path, heatmap_path)
            
            # Read heatmap back as base64
            with open(heatmap_path, "rb") as image_file:
                heatmap_base64 = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Cleanup
            if os.path.exists(temp_path): os.remove(temp_path)
            if os.path.exists(heatmap_path): os.remove(heatmap_path)
            
            prediction_label = "FAKE" if result['prediction'] == 1 else "REAL"
            confidence = float(result['confidence'][result['prediction']])
            
            return {
                'success': True,
                'verdict': prediction_label,
                'confidence': confidence,
                'heatmap_overlay': f"data:image/jpeg;base64,{heatmap_base64}",
                'forensic_reasoning': result['report']['forensic_details']['key_findings'][:3]
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
