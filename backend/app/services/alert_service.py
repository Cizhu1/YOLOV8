import os
import time
import cv2
from typing import Optional
from flask import current_app
from app import db
from app.models.alert_log import AlertLog


class AlertService:
    _last_alert_at = {}

    @staticmethod
    def has_violation(stats: dict) -> bool:
        return (stats.get('no_mask', 0) > 0) or (stats.get('improper_mask', 0) > 0)

    @staticmethod
    def build_message(stats: dict) -> str:
        messages = []
        if stats.get('no_mask', 0) > 0:
            messages.append(f"未佩戴口罩 {stats['no_mask']} 人")
        if stats.get('improper_mask', 0) > 0:
            messages.append(f"不规范佩戴口罩 {stats['improper_mask']} 人")
        return '，'.join(messages) if messages else '未发现违规行为'

    @classmethod
    def _can_emit_alert(cls, throttle_key: Optional[str], message: str, cooldown_seconds: Optional[float]):
        if not throttle_key or not cooldown_seconds or cooldown_seconds <= 0:
            return True

        cache_key = f'{throttle_key}:{message}'
        now = time.monotonic()
        last_at = cls._last_alert_at.get(cache_key)
        if last_at is not None and now - last_at < cooldown_seconds:
            return False

        cls._last_alert_at[cache_key] = now
        return True

    @classmethod
    def create_alert(
        cls,
        record_id: Optional[int],
        stats: dict,
        frame=None,
        throttle_key: Optional[str] = None,
        cooldown_seconds: Optional[float] = None
    ):
        if not cls.has_violation(stats):
            return None

        message = cls.build_message(stats)
        if not cls._can_emit_alert(throttle_key, message, cooldown_seconds):
            return None

        snapshot_url = None
        if frame is not None and current_app.config['SAVE_VIOLATION_SNAPSHOT']:
            snapshot_name = f"violation_{record_id or 'rt'}_{os.urandom(4).hex()}.jpg"
            snapshot_abs = os.path.join(current_app.config['RESULT_DIR'], snapshot_name)
            cv2.imwrite(snapshot_abs, frame)
            snapshot_url = AlertService.to_static_url(snapshot_abs)

        level = 'danger' if stats.get('no_mask', 0) > 0 else 'warning'
        alert = AlertLog(
            record_id=record_id,
            alert_type='mask_violation',
            alert_level=level,
            message=message,
            snapshot_path=snapshot_url
        )
        db.session.add(alert)
        db.session.commit()
        return alert

    @staticmethod
    def to_static_url(abs_path: str):
        static_root = os.path.join(current_app.root_path, 'static')
        relative_path = os.path.relpath(abs_path, static_root).replace('\\', '/')
        return f"/static/{relative_path}"
