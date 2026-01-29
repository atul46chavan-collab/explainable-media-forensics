from sqlalchemy.orm import Session
from models import AnalysisReport
from datetime import datetime

class PersistenceService:
    @staticmethod
    def save_analysis(db: Session, data: dict):
        """Save analysis report to database."""
        try:
            report = AnalysisReport(
                filename=data.get('filename'),
                prediction=data.get('prediction'),
                confidence=data.get('confidence'),
                confidence_level=data.get('confidence_level'),
                report_text=data.get('report_text'),
                html_report=data.get('html_report'),
                feature_values=data.get('feature_values'),
                forensic_reasoning=data.get('forensic_reasoning'),
                heatmap_url=data.get('heatmap_url'),
                original_url=data.get('original_url'),
                image_hash=data.get('image_hash')
            )
            db.add(report)
            db.commit()
            db.refresh(report)
            return report
        except Exception as e:
            db.rollback()
            print(f"❌ Error saving to database: {e}")
            return None

    @staticmethod
    def get_history(db: Session, limit: int = 50):
        """Fetch last N analysis reports from database."""
        try:
            return db.query(AnalysisReport).order_by(AnalysisReport.created_at.desc()).limit(limit).all()
        except Exception as e:
            print(f"❌ Error fetching from database: {e}")
            return []
