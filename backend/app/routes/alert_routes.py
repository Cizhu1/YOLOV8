from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.models.alert_log import AlertLog
from app.utils.response import success


alert_bp = Blueprint('alerts', __name__)


@alert_bp.get('')
@alert_bp.get('/')
@jwt_required()
def get_alerts():
    rows = AlertLog.query.order_by(AlertLog.id.desc()).all()
    return success([row.to_dict() for row in rows], '查询成功')
