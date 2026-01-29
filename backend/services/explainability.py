"""
Explainability Module for Forensic Analysis

Maps forensic features to human-readable explanations of why an image
is classified as REAL or FAKE. Focuses on interpretability for
academic and forensic purposes.
"""

import numpy as np
from typing import Dict, List, Tuple


class ForensicExplainer:
    """
    Explains predictions by mapping feature values and importance to
    forensic reasoning about image authenticity.
    """
    
    # Feature names in order (must match training feature extraction)
    FEATURE_NAMES = [
        "Edge Density", "Edge Variance",
        "Laplacian Variance", "LBP_1", "LBP_2", "LBP_3", "LBP_4", 
        "LBP_5", "LBP_6", "LBP_7", "LBP_8", "LBP_9", "LBP_10",
        "Mean Intensity", "Std Intensity", "Intensity Range",
        "FFT Energy", "HOG_1", "HOG_2", "HOG_3", "HOG_4", 
        "HOG_5", "HOG_6", "HOG_7", "HOG_8", "HOG_9"
    ]
    
    # Forensic interpretations for each feature group
    FORENSIC_MEANINGS = {
        "edge_density": "Proportion of detected edges - AI images often have unnatural edge distributions",
        "edge_variance": "Variation in edge patterns - Natural images have more consistent edge structure",
        "laplacian_variance": "Texture smoothness indicator - AI-generated content is often too smooth or too chaotic",
        "lbp_texture": "Local texture patterns - AI synthesis creates distinctive local texture artifacts",
        "intensity_mean": "Average brightness - AI-generated images may have uniform or biased brightness",
        "intensity_std": "Brightness variation - Lack of natural intensity variation indicates artificial generation",
        "intensity_range": "Pixel value range - Limited range suggests compression or generation constraints",
        "fft_energy": "Frequency domain characteristics - AI images have different frequency signatures than natural images",
        "hog_gradients": "Edge orientation patterns - AI-generated content has unnatural gradient distributions"
    }

    def __init__(self, model=None):
        """Initialize with an optional model."""
        self.model = model

    @staticmethod
    def get_feature_group(feature_name: str) -> str:
        """Classify a feature into its forensic group."""
        if "Edge" in feature_name: return "edge_density"
        elif "Laplacian" in feature_name or "LBP" in feature_name: return "lbp_texture"
        elif "Intensity" in feature_name: return "intensity"
        elif "FFT" in feature_name: return "fft_energy"
        elif "HOG" in feature_name: return "hog_gradients"
        return "unknown"
    
    @staticmethod
    def explain_features(
        features: np.ndarray,
        feature_importance: np.ndarray = None,
        prediction: int = 0,
        confidence: np.ndarray = None,
        top_k: int = 5
    ) -> Dict:
        """
        Generate human-readable explanation of model decision.
        """
        if feature_importance is None:
            # Fallback for when importance is not provided
            feature_importance = np.zeros(len(features))
            # If features is actually an instance of ForensicExplainer (from instance call)
            if hasattr(features, 'model'):
                # This handles the case: explainer.explain_features(test_features)
                # But wait, staticmethod doesn't get self. 
                # If called as explainer.explain_features(test_features), 
                # 'features' will be 'test_features', and 'self' is lost.
                pass

        if confidence is None:
            confidence = np.array([0.5, 0.5])

        label = "FAKE" if prediction == 1 else "REAL"
        
        # Get top contributing features
        top_indices = np.argsort(feature_importance)[-top_k:][::-1]
        top_features = [
            {
                "name": ForensicExplainer.FEATURE_NAMES[idx],
                "value": float(features[idx]),
                "importance": float(feature_importance[idx]),
                "group": ForensicExplainer.get_feature_group(ForensicExplainer.FEATURE_NAMES[idx])
            }
            for idx in top_indices
        ]
        
        # Generate feature-level explanations
        feature_explanations = ForensicExplainer._generate_feature_explanations(top_features)
        
        # Generate overall forensic reasoning
        forensic_reasoning = ForensicExplainer._generate_reasoning(
            prediction, confidence, top_features
        )
        
        return {
            "prediction": label,
            "confidence_real": float(confidence[0]),
            "confidence_fake": float(confidence[1]),
            "decision_confidence": float(max(confidence)),
            "top_contributing_features": top_features,
            "top_features": top_features,  # For compatibility
            "feature_explanations": feature_explanations,
            "forensic_reasoning": forensic_reasoning
        }
    
    @staticmethod
    def _generate_feature_explanations(top_features: List[Dict]) -> List[str]:
        """Generate natural language explanations for top features."""
        explanations = []
        for feature in top_features:
            name = feature["name"]
            value = feature["value"]
            importance = feature["importance"]
            explanation = ForensicExplainer._interpret_feature(name, value)
            if explanation:
                explanations.append(f"{name}: {explanation} (importance: {importance:.4f})")
        return explanations
    
    @staticmethod
    def _interpret_feature(feature_name: str, value: float) -> str:
        """Generate interpretation for a specific feature value."""
        if "Edge Density" in feature_name:
            return "Low edge density" if value < 0.05 else "High edge density" if value > 0.20 else "Moderate edge density"
        elif "Edge Variance" in feature_name:
            return "Low edge variance" if value < 0.01 else "High edge variance" if value > 0.03 else "Moderate edge variance"
        elif "Laplacian" in feature_name:
            return "Low texture variance" if value < 50 else "High texture variance" if value > 500 else "Moderate texture complexity"
        elif "LBP" in feature_name:
            return "Local texture pattern analyzed"
        return "Forensic feature analyzed"
    
    @staticmethod
    def _generate_reasoning(prediction: int, confidence: np.ndarray, top_features: List[Dict]) -> Dict:
        """Generate overall forensic reasoning."""
        label = "FAKE" if prediction == 1 else "REAL"
        decision_confidence = max(confidence)
        
        confidence_level = "high" if decision_confidence > 0.85 else "moderate" if decision_confidence > 0.70 else "low"
        
        reasons = []
        groups = set(f["group"] for f in top_features)
        if prediction == 1:
            if "edge_density" in groups: reasons.append("Unnatural edge patterns detected")
            if "lbp_texture" in groups: reasons.append("Anomalous texture patterns detected")
        else:
            reasons.append("Patterns consistent with authentic images")

        return {
            "prediction": label,
            "confidence_level": confidence_level,
            "confidence_description": f"Prediction has {confidence_level} confidence",
            "confidence_score": float(decision_confidence),
            "contributing_factors": reasons if reasons else ["Analysis complete"],
            "forensic_analysis": ForensicExplainer.FORENSIC_MEANINGS
        }
