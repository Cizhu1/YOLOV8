from datetime import datetime
from app import db


class Device(db.Model):
    __tablename__ = 'devices'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False, default='本设备')
    camera_index = db.Column(db.Integer, nullable=False, default=0)
    device_type = db.Column(db.String(30), nullable=False, default='local')
    status = db.Column(db.String(30), nullable=False, default='online')
    is_builtin = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'camera_index': self.camera_index,
            'device_type': self.device_type,
            'status': self.status,
            'online': self.status == 'online',
            'is_builtin': self.is_builtin,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else '',
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else '',
        }
