from datetime import datetime, timedelta
from flask import Blueprint
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app import db
from app.models.detection_record import DetectionRecord
from app.models.alert_log import AlertLog
from app.utils.response import success


dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.get('/summary')
@jwt_required()
def summary():
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    yesterday = today - timedelta(days=1)

    totals = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
        func.sum(DetectionRecord.correct_count),
        func.sum(DetectionRecord.no_mask_count),
        func.sum(DetectionRecord.improper_count)
    ).first()
    alert_count = db.session.query(func.count(AlertLog.id)).scalar() or 0

    today_totals = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
        func.sum(DetectionRecord.correct_count),
        func.sum(DetectionRecord.no_mask_count),
        func.sum(DetectionRecord.improper_count)
    ).filter(
        DetectionRecord.created_at >= today,
        DetectionRecord.created_at < tomorrow
    ).first()

    yesterday_totals = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
    ).filter(
        DetectionRecord.created_at >= yesterday,
        DetectionRecord.created_at < today
    ).first()

    days = []
    for i in range(6, -1, -1):
        day = datetime.now().date() - timedelta(days=i)
        next_day = day + timedelta(days=1)
        row = db.session.query(
            func.count(DetectionRecord.id),
            func.sum(DetectionRecord.total_count),
            func.sum(DetectionRecord.correct_count),
            func.sum(DetectionRecord.no_mask_count),
            func.sum(DetectionRecord.improper_count),
        ).filter(
            DetectionRecord.created_at >= day,
            DetectionRecord.created_at < next_day
        ).first()
        days.append({
            'date': day.strftime('%m-%d'),
            'records': int(row[0] or 0),
            'people': int(row[1] or 0),
            'correct_mask': int(row[2] or 0),
            'no_mask': int(row[3] or 0),
            'improper_mask': int(row[4] or 0),
        })

    latest_records = DetectionRecord.query.order_by(DetectionRecord.id.desc()).limit(6).all()
    latest_alerts = AlertLog.query.order_by(AlertLog.id.desc()).limit(6).all()
    today_records = int(today_totals[0] or 0)
    yesterday_records = int(yesterday_totals[0] or 0)
    today_people = int(today_totals[1] or 0)
    yesterday_people = int(yesterday_totals[1] or 0)

    def rate(current, previous):
        if previous <= 0:
            return 100 if current > 0 else 0
        return round(((current - previous) / previous) * 100, 1)

    return success({
        'overview': {
            'total_records': int(totals[0] or 0),
            'total_people': int(totals[1] or 0),
            'correct_count': int(totals[2] or 0),
            'no_mask_count': int(totals[3] or 0),
            'improper_count': int(totals[4] or 0),
            'alert_count': int(alert_count),
        },
        'today': {
            'records': today_records,
            'people': today_people,
            'correct_count': int(today_totals[2] or 0),
            'no_mask_count': int(today_totals[3] or 0),
            'improper_count': int(today_totals[4] or 0),
            'record_rate': rate(today_records, yesterday_records),
            'people_rate': rate(today_people, yesterday_people),
        },
        'trend': days,
        'latest_records': [item.to_dict() for item in latest_records],
        'latest_alerts': [item.to_dict() for item in latest_alerts],
    }, '获取成功')
