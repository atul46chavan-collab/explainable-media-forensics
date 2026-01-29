from flask import Blueprint, jsonify
from db import SessionLocal
from models import AnalysisReport

history_bp = Blueprint('history', __name__)

@history_bp.route('/api/history', methods=['GET'])
def get_history():
    db = SessionLocal()
    try:
        reports = db.query(AnalysisReport).order_by(AnalysisReport.created_at.desc()).limit(50).all()
        return jsonify([r.to_dict() for r in reports])
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()
