from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from db import Base

class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    prediction = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    confidence_level = Column(String(50))
    report_text = Column(Text)
    forensic_reasoning = Column(JSONB)
    feature_values = Column(JSONB)
    image_hash = Column(String(64), index=True)
    heatmap_url = Column(String(500))
    original_url = Column(String(500))
    html_report = Column(Text)
    media_type = Column(String(50), default='image')
    video_metadata = Column(JSONB, nullable=True) # {duration, fps, total_frames}
    timestamps = Column(JSONB, nullable=True)     # [{timestamp, prediction, confidence}]
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "prediction": self.prediction,
            "confidence": self.confidence,
            "confidence_level": self.confidence_level,
            "timestamp": self.created_at.isoformat(),
            "created_at": self.created_at.isoformat(),
            "image_hash": self.image_hash,
            "heatmap_url": self.heatmap_url,
            "heatmap_path": self.heatmap_url,
            "original_url": self.original_url,
            "forensic_reasoning": self.forensic_reasoning,
            "feature_values": self.feature_values,
            "report_text": self.report_text,
            "html_report": self.html_report,
            "media_type": self.media_type or 'image',
            "video_metadata": self.video_metadata,
            "timestamps": self.timestamps
        }
