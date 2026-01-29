import cv2
import numpy as np
import os

class HeatmapService:
    """Service to generate forensic heatmap visualizations."""

    @staticmethod
    def generate_heatmap(image_path, output_path):
        """
        Generate a forensic heatmap based on local texture and edge anomalies.
        
        Args:
            image_path: Path to the original image.
            output_path: Path to save the generated heatmap.
            
        Returns:
            Relative URL to the heatmap.
        """
        img = cv2.imread(image_path)
        if img is None:
            return None

        # Convert to grayscale for analysis
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 1. Texture Anomaly (Local Laplacian Variance)
        # Higher values often indicate high-frequency artifacts or sharpening
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        texture_map = np.abs(laplacian)
        texture_map = cv2.GaussianBlur(texture_map, (15, 15), 0)
        
        # 2. Edge Anomaly (Canny Edge Density)
        # AI images often have subtle edge inconsistencies
        edges = cv2.Canny(gray, 50, 150)
        edge_map = cv2.GaussianBlur(edges.astype(float), (25, 25), 0)
        
        # 3. Intensity Variation Map
        # Local variance can highlight artificial blending
        local_mean = cv2.blur(gray.astype(float), (15, 15))
        local_sq_mean = cv2.blur(gray.astype(float)**2, (15, 15))
        var_map = np.sqrt(np.maximum(local_sq_mean - local_mean**2, 0))
        
        # Combine maps (normalized)
        texture_norm = cv2.normalize(texture_map, None, 0, 1, cv2.NORM_MINMAX)
        edge_norm = cv2.normalize(edge_map, None, 0, 1, cv2.NORM_MINMAX)
        var_norm = cv2.normalize(var_map, None, 0, 1, cv2.NORM_MINMAX)
        
        # Weighted combination for anomaly score
        # Texture and edge anomalies are usually stronger indicators in classical forensics
        anomaly_score = (texture_norm * 0.4 + edge_norm * 0.4 + var_norm * 0.2)
        anomaly_score = cv2.normalize(anomaly_score, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        
        # Apply colormap (Jet: blue is low, red is high anomaly)
        heatmap = cv2.applyColorMap(anomaly_score, cv2.COLORMAP_JET)
        
        # Blend with original image for visualization (50% overlay)
        overlay = cv2.addWeighted(img, 0.5, heatmap, 0.5, 0)
        
        # Save both standalone heatmap and overlay?
        # Requirement says "Overlay heatmap on original image"
        cv2.imwrite(output_path, overlay)
        
        return True
