from datetime import datetime, timedelta

from flask import Blueprint, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from sqlalchemy import func

from app import db
from app.models.alert_log import AlertLog
from app.models.assistant_log import AssistantLog
from app.models.detection_record import DetectionRecord
from app.services.assistant_service import ask_deepseek
from app.utils.response import fail, success


assistant_bp = Blueprint('assistant', __name__)


def _current_user_id():
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        return int(identity) if identity is not None else None
    except Exception:
        return None


def _to_int(value):
    return int(value or 0)


def _format_detection(record):
    if not record:
        return '暂无检测记录'

    return (
        f'记录ID {record.id}，类型 {record.file_type}，总人数 {record.total_count}，'
        f'正确佩戴 {record.correct_count}，未佩戴 {record.no_mask_count}，'
        f'不规范佩戴 {record.improper_count}，时间 {record.created_at:%Y-%m-%d %H:%M:%S}'
    )


def _format_alert(alert):
    if not alert:
        return '暂无告警记录'

    return (
        f'告警ID {alert.id}，类型 {alert.alert_type}，等级 {alert.alert_level}，'
        f'内容 {alert.message}，时间 {alert.created_at:%Y-%m-%d %H:%M:%S}'
    )


def build_assistant_context(frontend_context=''):
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)

    totals = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
        func.sum(DetectionRecord.correct_count),
        func.sum(DetectionRecord.no_mask_count),
        func.sum(DetectionRecord.improper_count),
    ).first()

    today_totals = db.session.query(
        func.count(DetectionRecord.id),
        func.sum(DetectionRecord.total_count),
        func.sum(DetectionRecord.correct_count),
        func.sum(DetectionRecord.no_mask_count),
        func.sum(DetectionRecord.improper_count),
    ).filter(
        DetectionRecord.created_at >= today,
        DetectionRecord.created_at < tomorrow,
    ).first()

    today_alert_count = db.session.query(func.count(AlertLog.id)).filter(
        AlertLog.created_at >= today,
        AlertLog.created_at < tomorrow,
    ).scalar()

    trend_lines = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        next_day = day + timedelta(days=1)
        row = db.session.query(
            func.count(DetectionRecord.id),
            func.sum(DetectionRecord.total_count),
            func.sum(DetectionRecord.no_mask_count),
            func.sum(DetectionRecord.improper_count),
        ).filter(
            DetectionRecord.created_at >= day,
            DetectionRecord.created_at < next_day,
        ).first()
        trend_lines.append(
            f'{day:%m-%d}: 检测{_to_int(row[0])}次，人数{_to_int(row[1])}，'
            f'未佩戴{_to_int(row[2])}，不规范{_to_int(row[3])}'
        )

    latest_record = DetectionRecord.query.order_by(DetectionRecord.id.desc()).first()
    latest_alert = AlertLog.query.order_by(AlertLog.id.desc()).first()

    context = [
        f'当前日期：{today:%Y-%m-%d}',
        '系统页面：图片检测、实时检测、检测记录、告警记录、统计分析、设备管理、用户管理。',
        (
            f'累计统计：检测{_to_int(totals[0])}次，检测人数{_to_int(totals[1])}，'
            f'正确佩戴{_to_int(totals[2])}，未佩戴{_to_int(totals[3])}，'
            f'不规范佩戴{_to_int(totals[4])}。'
        ),
        (
            f'今日统计：检测{_to_int(today_totals[0])}次，检测人数{_to_int(today_totals[1])}，'
            f'正确佩戴{_to_int(today_totals[2])}，未佩戴{_to_int(today_totals[3])}，'
            f'不规范佩戴{_to_int(today_totals[4])}，告警{_to_int(today_alert_count)}条。'
        ),
        '最近7天趋势：' + '；'.join(trend_lines),
        '最近一次检测：' + _format_detection(latest_record),
        '最近一条告警：' + _format_alert(latest_alert),
    ]

    if frontend_context:
        context.append(f'前端页面上下文：{frontend_context[:1000]}')

    return '\n'.join(context)


def _save_assistant_log(user_id, question, answer):
    log = AssistantLog(user_id=user_id, question=question, answer=answer)
    db.session.add(log)
    db.session.commit()
    return log.id


@assistant_bp.post('/chat')
def chat():
    data = request.get_json(silent=True) or {}
    question = data.get('question', '').strip()
    frontend_context = data.get('context', '').strip()

    if not question:
        return fail('问题不能为空', 400)

    try:
        context = build_assistant_context(frontend_context)
        answer = ask_deepseek(question, context)
        log_id = None
        try:
            log_id = _save_assistant_log(_current_user_id(), question, answer)
        except Exception:
            db.session.rollback()

        return success({
            'answer': answer,
            'log_id': log_id,
        }, 'success')
    except Exception as exc:
        db.session.rollback()
        return fail(f'AI助手调用失败：{exc}', 500)
