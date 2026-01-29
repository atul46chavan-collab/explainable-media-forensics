"""
Forensic Report Generator

Generates structured, human-readable forensic reports for non-technical users.
"""

import json
import os
import cv2
import numpy as np
from datetime import datetime
from typing import Dict, Any, List


class ForensicReportGenerator:
    """Generate comprehensive, human-readable forensic analysis reports."""
    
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
            "media_type": "Image",
            "filesize_mb": round(file_stat.st_size / (1024 * 1024), 2),
            "modified_date": datetime.fromtimestamp(file_stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "dimensions": f"{img.shape[1]}x{img.shape[0]}"
        }
    
    @staticmethod
    def generate_conclusion(prediction_label: str, confidence_score: float, reasoning: Dict) -> str:
        """Generate a natural language forensic conclusion paragraph."""
        conf_percent = round(confidence_score * 100, 1)
        level = reasoning.get('confidence_level', 'moderate').upper()
        
        if prediction_label == "FAKE":
            return (f"Forensic Assessment: The digital asset possesses anatomical and structural inconsistencies "
                    f"highly symptomatic of synthetic generation (Deepfake). With a confidence index of {conf_percent}%, "
                    f"the model identifies patterns that do not occur in natural light-capture photography. "
                    f"The {level} confidence indicates a clear presence of digital fingerprints associated with AI manipulation.")
        else:
            return (f"Forensic Assessment: The digital asset aligns with natural light-capture characteristics. "
                    f"With a confidence index of {conf_percent}%, analysis shows no significant structural anomalies "
                    f"or frequency domain artifacts typically found in AI-generated imagery. "
                    f"This assessment is provided with {level} confidence based on current model calibration.")

    @staticmethod
    def create_image_report(
        image_path: str,
        prediction: int,
        confidence: np.ndarray,
        features: List[float],
        feature_importance: np.ndarray,
        explanation: Dict
    ) -> Dict[str, Any]:
        """
        Create a human-readable forensic report data structure.
        """
        label = "FAKE" if prediction == 1 else "REAL"
        confidence_val = float(confidence[prediction])
        reasoning = explanation.get('forensic_reasoning', {})
        
        metadata = ForensicReportGenerator.get_image_metadata(image_path)
        conclusion = ForensicReportGenerator.generate_conclusion(label, confidence_val, reasoning)
        
        # Human-readable findings
        findings = reasoning.get('contributing_factors', ["Analysis complete."])
        
        report = {
            "metadata": {
                "filename": metadata.get('filename', 'Unknown'),
                "media_type": "Image",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "file_info": metadata
            },
            "analysis": {
                "prediction": label,
                "confidence_percent": round(confidence_val * 100, 2),
                "confidence_level": reasoning.get('confidence_level', 'moderate'),
                "scores": {
                    "real": round(float(confidence[0]) * 100, 2),
                    "fake": round(float(confidence[1]) * 100, 2)
                }
            },
            "forensic_details": {
                "key_findings": findings,
                "top_features": explanation.get('top_contributing_features', []),
                "conclusion_paragraph": conclusion
            }
        }
        
        return report

    @staticmethod
    def create_video_report(
        video_path: str,
        frame_results: Dict,
        aggregated_prediction: int,
        aggregated_confidence: np.ndarray,
        explanation: Dict
    ) -> Dict[str, Any]:
        """
        Create a human-readable forensic report for a video asset.
        """
        label = "FAKE" if aggregated_prediction == 1 else "REAL"
        confidence_val = float(aggregated_confidence[aggregated_prediction])
        reasoning = explanation.get('forensic_reasoning', {})
        
        # Calculate statistics
        total_frames = len(frame_results)
        fake_frames = sum(1 for f in frame_results.values() if f['prediction'] == 1)
        fake_percent = round((fake_frames / total_frames * 100) if total_frames > 0 else 0, 2)
        
        # Identify suspicious timestamps
        suspicious_timestamps = []
        for frame_num, result in frame_results.items():
            if result['prediction'] == 1:
                suspicious_timestamps.append(int(frame_num))

        report = {
            "metadata": {
                "filename": os.path.basename(video_path),
                "media_type": "Video",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_frames_analyzed": total_frames
            },
            "analysis": {
                "prediction": label,
                "confidence_percent": round(confidence_val * 100, 2),
                "fake_frame_percentage": fake_percent,
                "suspicious_frame_count": fake_frames,
                "suspicious_frames": suspicious_timestamps
            },
            "forensic_details": {
                "key_findings": reasoning.get('contributing_factors', ["Analysis complete across multiple frames."]),
                "top_features": explanation.get('top_contributing_features', []),
                "conclusion_paragraph": ForensicReportGenerator.generate_conclusion(label, confidence_val, reasoning)
            }
        }
        
        return report

    @staticmethod
    def save_report_json(report: Dict, output_path: str):
        """Save report to JSON file."""
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=4)

    @staticmethod
    def save_report_txt(report: Dict) -> str:
        """
        Return report as a formatted human-readable text string.
        """
        meta = report['metadata']
        ana = report['analysis']
        details = report['forensic_details']
        
        txt = []
        txt.append("=" * 60)
        txt.append("           Official Digital Forensic Report")
        txt.append("=" * 60)
        txt.append(f"File Name:  {meta['filename']}")
        txt.append(f"Artifact:   {meta['media_type']}")
        txt.append(f"Timestamp:  {meta['timestamp']}")
        txt.append("-" * 60)
        txt.append(f"Verdict:    {ana['prediction']}")
        txt.append(f"Confidence: {ana['confidence_percent']}%")
        txt.append("-" * 60)
        txt.append("\nFORENSIC CONCLUSIONS:")
        txt.append(details['conclusion_paragraph'])
        
        txt.append("\nKEY INDICATORS:")
        for factor in details['key_findings']:
            txt.append(f" • {factor}")
            
        txt.append("\nDETECTION SUMMARY:")
        for feat in details['top_features'][:5]:
            impact = "High" if feat['importance'] > 0.05 else "Medium"
            txt.append(f" • {feat['name']}: [{impact}] - {feat['value']:.4f}")
            
        txt.append("\n" + "=" * 60)
        txt.append("  Generated by ForensicEye Enterprise Pipeline")
        txt.append("=" * 60)
        
        return "\n".join(txt)

    @staticmethod
    def generate_html_report(report: Dict) -> str:
        """
        Generate a professional standalone HTML report for UI injection.
        """
        meta = report['metadata']
        ana = report['analysis']
        details = report['forensic_details']
        
        findings_html = "".join([f"<li>{f}</li>" for f in details['key_findings']])
        features_html = "".join([
            f"<tr><td>{f['name']}</td><td>{f['value']:.4f}</td><td>{f['importance']:.4f}</td></tr>" 
            for f in details['top_features'][:5]
        ])
        
        verdict_class = "v-fake" if ana['prediction'] == "FAKE" else "v-real"
        
        html = f"""
        <div class="f-report">
            <style>
                .f-report {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #333; background: #fff; padding: 40px; border-radius: 4px; max-width: 800px; margin: auto; }}
                .f-header {{ border-bottom: 2px solid #000; padding-bottom: 20px; margin-bottom: 30px; }}
                .f-section {{ margin-bottom: 30px; }}
                .f-section h3 {{ border-bottom: 1px solid #eee; padding-bottom: 10px; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 1px; color: #666; }}
                .v-box {{ padding: 20px; text-align: center; font-size: 1.5rem; font-weight: 800; margin-bottom: 30px; border: 2px solid #000; }}
                .v-fake {{ color: #d00; border-color: #d00; background: #fff5f5; }}
                .v-real {{ color: #080; border-color: #080; background: #f5fff5; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ padding: 12px; border-bottom: 1px solid #eee; text-align: left; font-size: 0.9rem; }}
                th {{ background: #f9f9f9; font-weight: 600; color: #666; }}
                .m-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; font-size: 0.85rem; color: #666; }}
                .conclusion-p {{ line-height: 1.6; font-size: 1.1rem; color: #000; }}
            </style>
            
            <div class="f-header">
                <h1>Digital Authenticity Assessment</h1>
                <div class="m-grid">
                    <div><strong>CERTIFICATE ID:</strong> {meta['timestamp'].replace(' ', 'T').replace(':', '')}</div>
                    <div><strong>DATE:</strong> {meta['timestamp']}</div>
                    <div><strong>FILE:</strong> {meta['filename']}</div>
                    <div><strong>TYPE:</strong> {meta.get('media_type', 'N/A')}</div>
                    <div><strong>DIMENSIONS:</strong> {meta.get('file_info', {}).get('dimensions', 'N/A')}</div>
                    <div><strong>SIZE:</strong> {meta.get('file_info', {}).get('filesize_mb', 'N/A')} MB</div>
                </div>
            </div>
            
            <div class="v-box {verdict_class}">
                VERDICT: {ana['prediction']} | CONFIDENCE: {ana['confidence_percent']}%
            </div>
            
            <div class="f-section">
                <h3>Forensic Conclusion</h3>
                <p class="conclusion-p">{details['conclusion_paragraph']}</p>
            </div>
            
            <div class="f-section">
                <h3>Key Indicators</h3>
                <ul style="line-height: 1.8;">{findings_html}</ul>
            </div>
            
            <div class="f-section">
                <h3>Signal Analysis Data</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Digital Marker</th>
                            <th>Sensor Value</th>
                            <th>Signal Weight</th>
                        </tr>
                    </thead>
                    <tbody>
                        {features_html}
                    </tbody>
                </table>
            </div>
            
            <div style="text-align: center; margin-top: 50px; font-size: 0.7rem; color: #999; border-top: 1px solid #eee; padding-top: 20px;">
                CONFIDENTIAL - EXPLAINABLE MEDIA FORENSICS SYSTEM (FORENSICEYE)
            </div>
        </div>
        """
        return html
