import os
import cv2
import numpy as np
import joblib
from skimage.feature import local_binary_pattern, hog

class ForensicClassifier:
    """Core classification engine for forensic analysis."""
    IMAGE_SIZE = (128, 128)

    @staticmethod
    def extract_features(image_path):
        """Extract all 26 forensic features from an image."""
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        img = cv2.resize(img, ForensicClassifier.IMAGE_SIZE)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 1. Edge Features
        edges = cv2.Canny(gray, 100, 200)
        edge_density = np.sum(edges > 0) / (edges.size + 1e-6)
        edge_variance = np.var(edges.astype(float)) / 255.0
        edge_features = [edge_density, edge_variance]
        
        # 2. Texture Features
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        lbp = local_binary_pattern(gray, P=8, R=1, method='uniform')
        lbp_hist, _ = np.histogram(lbp.ravel(), bins=10, range=(0, 10))
        lbp_hist = lbp_hist / (lbp_hist.sum() + 1e-6)
        texture_features = [laplacian_var] + lbp_hist.tolist()
        
        # 3. Intensity Features
        intensity_features = [np.mean(gray), np.std(gray), float(np.max(gray) - np.min(gray))]
        
        # 4. Frequency Features
        fft = np.fft.fft2(gray)
        magnitude = np.abs(np.fft.fftshift(fft))
        high_freq_energy = np.mean(magnitude)
        
        try:
            hog_features = hog(gray, orientations=9, pixels_per_cell=(8, 8), 
                              cells_per_block=(2, 2), block_norm='L2-Hys', visualize=False)
            hog_hist = np.array(hog_features[:9]).tolist() if len(hog_features) >= 9 else [0.0]*9
        except:
            hog_hist = [0.0]*9
            
        frequency_features = [float(high_freq_energy)] + hog_hist
        
        return edge_features + texture_features + intensity_features + frequency_features

    @staticmethod
    def predict(image_path, model):
        """Run prediction and return results with explanation and a human-readable report."""
        from explainability import ForensicExplainer
        from report_generator import ForensicReportGenerator
        
        features = ForensicClassifier.extract_features(image_path)
        if features is None:
            return None
        
        features_array = np.array(features).reshape(1, -1)
        prediction = model.predict(features_array)[0]
        confidence = model.predict_proba(features_array)[0]
        
        feature_importance = getattr(model, 'feature_importances_', np.zeros(len(features)))
        
        # 1. Generate Explanation
        explanation = ForensicExplainer.explain_features(
            np.array(features),
            feature_importance,
            int(prediction),
            confidence
        )
        
        # 2. Generate Human-Readable Report
        report = ForensicReportGenerator.create_image_report(
            image_path,
            int(prediction),
            confidence,
            features,
            feature_importance,
            explanation
        )
        
        # 3. Generate versions for convenience
        report_text = ForensicReportGenerator.save_report_txt(report)
        html_report = ForensicReportGenerator.generate_html_report(report)
        
        return {
            'prediction': int(prediction),
            'confidence': confidence.tolist(),
            'explanation': explanation,
            'report': report,
            'report_text': report_text,
            'html_report': html_report,
            'features': features
        }
