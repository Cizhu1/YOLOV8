import base64
import os
import time
import uuid

import cv2
import numpy as np
from flask import Blueprint, Response, current_app, request
from flask_jwt_extended import jwt_required

from app import db
from app.models.detection_record import DetectionRecord
from app.services.alert_service import AlertService
from app.services.yolo_service import YoloService
from app.utils.auth import current_user
from app.utils.file_utils import allowed_file, is_image, is_video, save_upload_file
from app.utils.response import fail, success


detect_bp = Blueprint('detect', __name__)


class CameraStreamState:
    running = False


def get_realtime_alert_cooldown() -> float:
    return float(current_app.config.get('REALTIME_ALERT_COOLDOWN_SECONDS', 5) or 0)


def get_realtime_jpeg_quality() -> int:
    quality = int(current_app.config.get('REALTIME_RESULT_JPEG_QUALITY', 75) or 75)
    return max(40, min(95, quality))


def open_camera_device(camera_index: int):
    capture_backends = [None]
    if os.name == 'nt':
        capture_backends.extend([cv2.CAP_DSHOW, cv2.CAP_MSMF])

    last_error = None
    for backend in capture_backends:
        cap = cv2.VideoCapture(camera_index) if backend is None else cv2.VideoCapture(camera_index, backend)
        if not cap.isOpened():
            last_error = f'camera backend {backend} failed to open'
            cap.release()
            continue

        ret, frame = cap.read()
        if ret and frame is not None:
            return cap

        last_error = f'camera backend {backend} opened but returned no frame'
        cap.release()

    raise RuntimeError(
        '摄像头打开失败，请检查设备是否被其他程序占用、CAMERA_INDEX 是否正确，以及系统是否已授予相机权限。'
        + (f' ({last_error})' if last_error else '')
    )


def read_camera_frame(cap, retries: int = 20, delay: float = 0.05):
    for _ in range(retries):
        ret, frame = cap.read()
        if ret and frame is not None:
            return frame
        time.sleep(delay)
    return None


def build_static_url(abs_path: str):
    static_root = os.path.join(current_app.root_path, 'static')
    relative_path = os.path.relpath(abs_path, static_root).replace('\\', '/')
    return f'/static/{relative_path}'


def save_record(original_name: str, source_path: str, result_path: str, file_type: str, stats: dict, user_id=None):
    record = DetectionRecord(
        user_id=user_id,
        original_name=original_name,
        source_path=source_path,
        result_path=result_path,
        file_type=file_type,
        total_count=stats.get('total_count', 0),
        correct_count=stats.get('correct_mask', 0),
        no_mask_count=stats.get('no_mask', 0),
        improper_count=stats.get('improper_mask', 0),
        unknown_count=stats.get('unknown', 0),
        inference_time=stats.get('inference_time', 0),
    )
    db.session.add(record)
    db.session.commit()
    return record


def encode_jpeg(frame, quality: int):
    ok, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise RuntimeError('实时画面编码失败')
    return buffer


@detect_bp.post('/upload')
@jwt_required()
def detect_upload():
    if 'file' not in request.files:
        return fail('请上传文件')

    file = request.files['file']
    if not file.filename:
        return fail('文件名为空')
    if not allowed_file(file.filename):
        return fail('文件格式不支持')

    try:
        user = current_user()
        original_name, _, file_path, _ = save_upload_file(file, current_app.config['UPLOAD_DIR'])
        if is_image(original_name):
            stats = YoloService.detect_image(file_path, current_app.config['RESULT_DIR'])
            record = save_record(
                original_name=original_name,
                source_path=build_static_url(file_path),
                result_path=build_static_url(stats['result_path']),
                file_type='image',
                stats=stats,
                user_id=user.id if user else None
            )
            if AlertService.has_violation(stats):
                result_img = cv2.imread(stats['result_path'])
                AlertService.create_alert(record.id, stats, result_img)
            return success({
                'mode': 'image',
                'record': record.to_dict(),
                'stats': {
                    'total_count': stats['total_count'],
                    'correct_mask': stats['correct_mask'],
                    'no_mask': stats['no_mask'],
                    'improper_mask': stats['improper_mask'],
                    'unknown': stats['unknown'],
                    'inference_time': stats['inference_time']
                }
            }, '图片检测完成')

        if is_video(original_name):
            stats = YoloService.detect_video(file_path, current_app.config['RESULT_DIR'])
            record = save_record(
                original_name=original_name,
                source_path=build_static_url(file_path),
                result_path=build_static_url(stats['result_path']),
                file_type='video',
                stats=stats,
                user_id=user.id if user else None
            )
            if AlertService.has_violation(stats):
                AlertService.create_alert(record.id, stats)
            return success({
                'mode': 'video',
                'record': record.to_dict(),
                'stats': stats
            }, '视频检测完成')

        return fail('暂不支持该文件类型')
    except Exception as e:
        current_app.logger.exception(e)
        return fail(f'检测失败: {str(e)}', 500)


@detect_bp.post('/frame')
@jwt_required()
def detect_browser_frame():
    if 'frame' not in request.files:
        return fail('请上传摄像头帧')

    file = request.files['frame']
    frame_bytes = file.read()
    if not frame_bytes:
      return fail('摄像头帧为空')

    try:
        frame_array = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(frame_array, cv2.IMREAD_COLOR)
        if frame is None:
            return fail('摄像头帧解析失败')

        plotted, stats = YoloService.detect_frame(frame)
        buffer = encode_jpeg(plotted, get_realtime_jpeg_quality())

        if AlertService.has_violation(stats):
            AlertService.create_alert(
                None,
                stats,
                plotted,
                throttle_key='browser_frame',
                cooldown_seconds=get_realtime_alert_cooldown()
            )

        persisted_record = None
        if request.form.get('persist') == 'true':
            frame_name = f"realtime_{uuid.uuid4().hex}.jpg"
            result_name = f"result_{frame_name}"
            frame_path = os.path.join(current_app.config['UPLOAD_DIR'], frame_name)
            result_path = os.path.join(current_app.config['RESULT_DIR'], result_name)
            cv2.imwrite(frame_path, frame)
            cv2.imwrite(result_path, plotted)

            user = current_user()
            persisted_record = save_record(
                original_name='实时检测帧.jpg',
                source_path=build_static_url(frame_path),
                result_path=build_static_url(result_path),
                file_type='camera',
                stats=stats,
                user_id=user.id if user else None
            )

        image_base64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
        return success({
            'image_base64': f'data:image/jpeg;base64,{image_base64}',
            'stats': stats,
            'record': persisted_record.to_dict() if persisted_record else None
        }, '实时帧检测完成')
    except Exception as e:
        current_app.logger.exception(e)
        return fail(f'实时帧检测失败: {str(e)}', 500)


def encode_mjpeg_frame(frame, quality: int):
    buffer = encode_jpeg(frame, quality)
    jpg_bytes = buffer.tobytes()
    return (b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + jpg_bytes + b'\r\n')


def generate_camera_stream(cap, camera_index, logger, jpeg_quality: int, alert_cooldown: float, first_frame=None, first_stats=None):
    CameraStreamState.running = True
    frame_count = 0

    try:
        if first_frame is not None:
            frame_count = 1
            yield encode_mjpeg_frame(first_frame, jpeg_quality)
            if first_stats and frame_count % 60 == 0 and AlertService.has_violation(first_stats):
                AlertService.create_alert(
                    None,
                    first_stats,
                    first_frame,
                    throttle_key=f'camera_stream:{camera_index}',
                    cooldown_seconds=alert_cooldown
                )

        empty_reads = 0
        while CameraStreamState.running:
            frame = read_camera_frame(cap, retries=3, delay=0.03)
            if frame is None:
                empty_reads += 1
                if empty_reads >= 3:
                    logger.warning('camera stream read failed, trying to reopen camera device')
                    cap.release()
                    try:
                        cap = open_camera_device(camera_index)
                        frame = read_camera_frame(cap, retries=5, delay=0.05)
                    except Exception as reopen_error:
                        logger.exception(reopen_error)
                        frame = None

                    empty_reads = 0
                    if frame is None:
                        time.sleep(0.1)
                        continue

                time.sleep(0.05)
                if frame is None:
                    continue

            empty_reads = 0
            plotted, stats = YoloService.detect_frame(frame)
            frame_count += 1

            if frame_count % 60 == 0 and AlertService.has_violation(stats):
                AlertService.create_alert(
                    None,
                    stats,
                    plotted,
                    throttle_key=f'camera_stream:{camera_index}',
                    cooldown_seconds=alert_cooldown
                )

            yield encode_mjpeg_frame(plotted, jpeg_quality)
    finally:
        cap.release()
        CameraStreamState.running = False


@detect_bp.get('/camera/status')
def camera_status():
    cap = None
    try:
        cap = open_camera_device(current_app.config['CAMERA_INDEX'])
        warmup_frame = None
        for _ in range(5):
            warmup_frame = read_camera_frame(cap, retries=2, delay=0.03)
            if warmup_frame is not None:
                break
        if warmup_frame is None:
            raise RuntimeError('摄像头已连接，但无法稳定读取画面')
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        return success({
            'camera_index': current_app.config['CAMERA_INDEX'],
            'width': width,
            'height': height,
        }, '摄像头已就绪')
    except Exception as e:
        current_app.logger.exception(e)
        return fail(str(e), 500)
    finally:
        if cap is not None:
            cap.release()


@detect_bp.get('/camera/stream')
def camera_stream():
    cap = None
    try:
        camera_index = current_app.config['CAMERA_INDEX']
        logger = current_app.logger
        cap = open_camera_device(camera_index)
        frame = None
        for _ in range(5):
            frame = read_camera_frame(cap, retries=2, delay=0.03)
            if frame is not None:
                break
        if frame is None:
            raise RuntimeError('摄像头已连接，但未能读取到有效画面')

        plotted, stats = YoloService.detect_frame(frame)
        jpeg_quality = get_realtime_jpeg_quality()
        alert_cooldown = get_realtime_alert_cooldown()
        return Response(
            generate_camera_stream(
                cap,
                camera_index,
                logger,
                jpeg_quality=jpeg_quality,
                alert_cooldown=alert_cooldown,
                first_frame=plotted,
                first_stats=stats
            ),
            mimetype='multipart/x-mixed-replace; boundary=frame'
        )
    except Exception as e:
        if cap is not None:
            cap.release()
        current_app.logger.exception(e)
        return fail(str(e), 500)


@detect_bp.post('/camera/stop')
@jwt_required()
def stop_camera():
    CameraStreamState.running = False
    return success(None, '实时检测已停止')
