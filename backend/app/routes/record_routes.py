from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app import db
from app.models.detection_record import DetectionRecord
from app.utils.response import success


record_bp = Blueprint('records', __name__)


@record_bp.get('')
@record_bp.get('/')
@jwt_required()
def get_records():
    file_type = request.args.get('file_type', '').strip()
    query = DetectionRecord.query
    if file_type:
        query = query.filter(DetectionRecord.file_type == file_type)
    records = query.order_by(DetectionRecord.id.desc()).all()
    return success([item.to_dict() for item in records], '查询成功')


@record_bp.get('/stats')
@jwt_required()
def get_stats():
    row = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
        func.sum(DetectionRecord.correct_count),
        func.sum(DetectionRecord.no_mask_count),
        func.sum(DetectionRecord.improper_count)
    ).first()

    total_records, total_people, correct_count, no_mask_count, improper_count = row
    return success({
        'total_records': int(total_records or 0),
        'total_people': int(total_people or 0),
        'correct_count': int(correct_count or 0),
        'no_mask_count': int(no_mask_count or 0),
        'improper_count': int(improper_count or 0),
    }, '统计成功')
