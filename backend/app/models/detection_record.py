from datetime import datetime
from app import db


class DetectionRecord(db.Model):
    __tablename__ = 'detection_records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    original_name = db.Column(db.String(255), nullable=False)
    source_path = db.Column(db.String(500), nullable=False)
    result_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(20), nullable=False, default='image')
    total_count = db.Column(db.Integer, nullable=False, default=0)
    correct_count = db.Column(db.Integer, nullable=False, default=0)
    no_mask_count = db.Column(db.Integer, nullable=False, default=0)
    improper_count = db.Column(db.Integer, nullable=False, default=0)
    unknown_count = db.Column(db.Integer, nullable=False, default=0)
    inference_time = db.Column(db.Float, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'original_name': self.original_name,
            'source_path': self.source_path,
            'result_path': self.result_path,
            'file_type': self.file_type,
            'total_count': self.total_count,
            'correct_count': self.correct_count,
            'no_mask_count': self.no_mask_count,
            'improper_count': self.improper_count,
            'unknown_count': self.unknown_count,
            'inference_time': self.inference_time,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
