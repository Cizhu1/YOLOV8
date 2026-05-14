from flask import Blueprint, current_app, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.device import Device
from app.utils.auth import admin_required
from app.utils.response import fail, success


device_bp = Blueprint('devices', __name__)


def ensure_builtin_device():
    if Device.query.count() > 0:
        return
    device = Device(
        name='本设备摄像头',
        location='本设备',
        camera_index=current_app.config['CAMERA_INDEX'],
        device_type='local',
        status='online',
        is_builtin=True,
    )
    db.session.add(device)
    db.session.commit()


@device_bp.get('')
@device_bp.get('/')
@jwt_required()
def list_devices():
    ensure_builtin_device()
    devices = Device.query.order_by(Device.is_builtin.desc(), Device.id.asc()).all()
    return success([device.to_dict() for device in devices], '查询成功')


@device_bp.post('')
@device_bp.post('/')
@admin_required
def create_device():
    ensure_builtin_device()
    data = request.get_json() or {}
    name = str(data.get('name', '')).strip()
    location = str(data.get('location', '')).strip()
    camera_index = data.get('camera_index', 0)

    if not name:
        return fail('设备名称不能为空')

    try:
        camera_index = int(camera_index)
    except (TypeError, ValueError):
        return fail('摄像头编号必须是数字')

    device = Device(
        name=name,
        location=location or name,
        camera_index=camera_index,
        device_type='camera',
        status='online',
        is_builtin=False,
    )
    db.session.add(device)
    db.session.commit()
    return success(device.to_dict(), '设备已添加')


@device_bp.patch('/<int:device_id>')
@admin_required
def update_device(device_id):
    device = Device.query.get(device_id)
    if not device:
        return fail('设备不存在', 404)

    data = request.get_json() or {}
    if 'name' in data:
        name = str(data.get('name', '')).strip()
        if not name:
            return fail('设备名称不能为空')
        device.name = name
    if 'location' in data:
        device.location = str(data.get('location', '')).strip() or device.name
    if 'status' in data:
        status = str(data.get('status', '')).strip()
        if status not in ['online', 'offline']:
            return fail('状态不合法')
        device.status = status
    db.session.commit()
    return success(device.to_dict(), '设备已更新')


@device_bp.delete('/<int:device_id>')
@admin_required
def delete_device(device_id):
    device = Device.query.get(device_id)
    if not device:
        return fail('设备不存在', 404)
    if device.is_builtin:
        return fail('本设备摄像头不能删除')
    db.session.delete(device)
    db.session.commit()
    return success(None, '设备已删除')
