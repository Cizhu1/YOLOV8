from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required
from app import db
from app.models.detection_record import DetectionRecord
from app.models.user import User
from app.utils.response import success, fail
from app.utils.auth import current_user, admin_required


auth_bp = Blueprint('auth', __name__)


@auth_bp.post('/register')
def register():
    data = request.get_json() or {}
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', '')).strip()
    nickname = str(data.get('nickname', '')).strip()

    if not username or not password:
        return fail('用户名和密码不能为空')
    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')

    user = User(username=username, nickname=nickname or username, role='user')
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(user.to_dict(), '注册成功')


@auth_bp.post('/login')
def login():
    data = request.get_json() or {}
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', '')).strip()

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return fail('用户名或密码错误', 401)

    token = create_access_token(identity=str(user.id))
    return success({'token': token, 'user': user.to_dict()}, '登录成功')


@auth_bp.get('/profile')
@jwt_required()
def profile():
    user = current_user()
    if not user:
        return fail('用户不存在', 404)
    return success(user.to_dict(), '获取成功')


@auth_bp.get('/users')
@admin_required
def list_users():
    users = User.query.order_by(User.id.desc()).all()
    return success([user.to_dict() for user in users], '查询成功')


@auth_bp.patch('/users/<int:user_id>')
@admin_required
def update_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return fail('用户不存在', 404)

    data = request.get_json() or {}
    nickname = str(data.get('nickname', user.nickname or '')).strip()
    role = str(data.get('role', user.role)).strip()

    if role not in ['admin', 'user']:
        return fail('角色不合法')
    if user.role == 'admin' and role != 'admin':
        admin_count = User.query.filter_by(role='admin').count()
        if admin_count <= 1:
            return fail('至少需要保留一个管理员')

    user.nickname = nickname or user.username
    user.role = role
    db.session.commit()
    return success(user.to_dict(), '用户已更新')


@auth_bp.delete('/users/<int:user_id>')
@admin_required
def delete_user(user_id):
    operator = current_user()
    user = User.query.get(user_id)
    if not user:
        return fail('用户不存在', 404)
    if operator and operator.id == user.id:
        return fail('不能删除当前登录账号')
    if user.role == 'admin':
        admin_count = User.query.filter_by(role='admin').count()
        if admin_count <= 1:
            return fail('至少需要保留一个管理员')

    DetectionRecord.query.filter_by(user_id=user.id).update({'user_id': None})
    db.session.delete(user)
    db.session.commit()
    return success(None, '用户已删除')
