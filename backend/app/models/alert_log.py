from datetime import datetime
from app import db


class AlertLog(db.Model):
    __tablename__ = 'alert_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    record_id = db.Column(db.Integer, db.ForeignKey('detection_records.id'), nullable=True)
    alert_type = db.Column(db.String(50), nullable=False)
    alert_level = db.Column(db.String(20), nullable=False, default='warning')
    message = db.Column(db.String(255), nullable=False)
    snapshot_path = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'record_id': self.record_id,
            'alert_type': self.alert_type,
            'alert_level': self.alert_level,
            'message': self.message,
            'snapshot_path': self.snapshot_path,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
