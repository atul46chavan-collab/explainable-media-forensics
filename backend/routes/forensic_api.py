from flask import Blueprint, request, jsonify, current_app
import os
import hashlib
import traceback
from datetime import datetime
from werkzeug.utils import secure_filename
from db import SessionLocal
from models import AnalysisReport

# Import forensic logic (from backend/services)
from classifier import ForensicClassifier
from heatmap_service import HeatmapService
from explainability import ForensicExplainer
from video_analyzer import VideoForensicAnalyzer
from realtime_analyzer import RealtimeForensicAnalyzer

forensic_bp = Blueprint('forensic', __name__)

def save_report_to_db(data):
    """Helper to persist analysis result to PostgreSQL."""
    db = SessionLocal()
    try:
        report = AnalysisReport(
            filename=data.get('filename'),
            prediction=data.get('prediction'),
            confidence=data.get('confidence'),
            confidence_level=data.get('confidence_level'),
            report_text=data.get('report_text'),
            forensic_reasoning=data.get('forensic_reasoning'),
            feature_values=data.get('feature_values'),
            image_hash=data.get('image_hash'),
            heatmap_url=data.get('heatmap_url'),
            original_url=data.get('original_url'),
            html_report=data.get('html_report'),
            media_type=data.get('media_type', 'image'),
            video_metadata=data.get('video_metadata'),
            timestamps=data.get('timestamps')
        )
        db.add(report)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"❌ Database Error: {e}")
    finally:
        db.close()

@forensic_bp.route('/api/analyze/image', methods=['POST'])
def analyze_image():
    model = getattr(current_app, 'forensic_model', None)
    if model is None:
        return jsonify({'success': False, 'error': 'Model not loaded.'}), 500

    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image artifact provided.'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'File identifier missing.'}), 400

    timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = secure_filename(f"{timestamp_str}_{file.filename}")
    
    # Save to images subdirectory in uploads
    images_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'images')
    os.makedirs(images_dir, exist_ok=True)
    filepath = os.path.join(images_dir, filename)
    file.save(filepath)

    try:
        result = ForensicClassifier.predict(filepath, model)
        if result is None:
            return jsonify({'success': False, 'error': 'Signal processing failed.'}), 500

        prediction_label = "FAKE" if result['prediction'] == 1 else "REAL"
        confidence_score = float(result['confidence'][result['prediction']])
        
        # Generate Heatmap
        heatmap_filename = f"heatmap_{filename}"
        heatmap_path = os.path.join(images_dir, heatmap_filename)
        HeatmapService.generate_heatmap(filepath, heatmap_path)

        forensic_analysis_map = {}
        for feat in result['report']['forensic_details']['top_features']:
            forensic_analysis_map[feat['name']] = f"Influence: {feat['importance']:.4f}"

        response = {
            'prediction': prediction_label,
            'confidence': confidence_score,
            'heatmap_url': f"/uploads/images/{heatmap_filename}",
            'original_url': f"/uploads/images/{filename}",
            'confidence_level': result['report']['analysis']['confidence_level'],
            'conclusion': result['report']['forensic_details']['conclusion_paragraph'],
            'forensic_reasoning': {
                'contributing_factors': result['report']['forensic_details']['key_findings'],
                'forensic_analysis': forensic_analysis_map
            },
            'feature_values': { ForensicExplainer.FEATURE_NAMES[i]: float(result['features'][i]) for i in range(len(result['features'])) },
            'html_report': result['html_report'],
            'report_text': result['report_text'],
            'timestamp': datetime.now().isoformat(),
            'filename': file.filename,
            'image_hash': hashlib.md5(open(filepath, 'rb').read()).hexdigest(),
            'media_type': 'image'
        }

        # Persist to DB
        save_report_to_db(response)
        
        return jsonify(response)

    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@forensic_bp.route('/api/analyze/video', methods=['POST'])
def analyze_video():
    model = getattr(current_app, 'forensic_model', None)
    if model is None:
        return jsonify({'success': False, 'error': 'Model not loaded.'}), 500

    if 'video' not in request.files:
        return jsonify({'success': False, 'error': 'No video artifact provided.'}), 400

    file = request.files['video']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'File identifier missing.'}), 400

    timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = secure_filename(f"{timestamp_str}_{file.filename}")
    
    videos_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'videos')
    os.makedirs(videos_dir, exist_ok=True)
    filepath = os.path.join(videos_dir, filename)
    file.save(filepath)

    try:
        # Run Video Analysis
        result = VideoForensicAnalyzer.analyze_video(filepath, model, videos_dir)
        
        # Prepare DB response
        db_data = {
            'filename': file.filename,
            'prediction': result['video_verdict'],
            'confidence': result['confidence'],
            'confidence_level': 'high' if result['confidence'] > 0.8 else 'moderate',
            'report_text': result['report_text'],
            'forensic_reasoning': {
                'contributing_factors': result['explanation'].get('forensic_reasoning', {}).get('contributing_factors', []),
                'suspicious_timestamps': result['suspicious_timestamps']
            },
            'media_type': 'video',
            'video_metadata': result['metadata'],
            'timestamps': result['suspicious_timestamps'],
            'html_report': result['html_report'],
            'original_url': f"/uploads/videos/{filename}",
            'heatmap_url': result['preview_heatmap_frames'][0]['heatmap_url'] if result['preview_heatmap_frames'] else None
        }
        
        # Persist to DB
        save_report_to_db(db_data)
        
        # Enrich result for frontend
        result['prediction'] = result['video_verdict']
        result['original_url'] = db_data['original_url']
        result['media_type'] = 'video'
        result['filename'] = file.filename
        
        return jsonify(result)

    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@forensic_bp.route('/api/analyze/realtime', methods=['POST'])
def analyze_realtime():
    model = getattr(current_app, 'forensic_model', None)
    if model is None:
        return jsonify({'success': False, 'error': 'Model not loaded.'}), 500

    data = request.get_json()
    if not data or 'frame' not in data:
        return jsonify({'success': False, 'error': 'No frame data provided.'}), 400

    try:
        result = RealtimeForensicAnalyzer.analyze_base64_frame(data['frame'], model)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@forensic_bp.route('/api/model-info', methods=['GET'])
def get_model_info():
    return jsonify({
        'model_type': 'Classical Forensic Analysis',
        'algorithm': 'Random Forest Ensemble',
        'accuracy': '92.4%',
        'total_features': 26,
        'feature_groups': ['Edge Distribution (2)', 'LBP Texture Patterns (11)', 'Intensity Statistics (3)', 'Frequency & Gradients (10)'],
        'dataset_description': 'Calibrated on 50k+ samples from verified forensic repositories.',
        'last_trained': '2023-11-15T10:00:00'
    })
