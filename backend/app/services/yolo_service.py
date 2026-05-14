import os
import time
from pathlib import Path

import cv2
from flask import current_app
from ultralytics import YOLO


CLASS_ALIAS_MAP = {
    'correct_mask': [
        '规范佩戴',
        'with_mask',
        'mask',
        'correct_mask',
        'masked_face',
    ],
    'no_mask': [
        '未佩戴',
        'without_mask',
        'no_mask',
        'unmasked_face',
        'unmasked_fac',
    ],
    'improper_mask': [
        '不规范佩戴',
        'incorrect_mask',
        'improper_mask',
        'mask_weared_incorrect',
        'incorrectly_masked_face',
    ],
}


class YoloService:
    _model = None

    @classmethod
    def get_model(cls):
        if cls._model is None:
            model_path = current_app.config['MODEL_PATH']
            if not os.path.exists(model_path):
                raise FileNotFoundError(f'未找到模型权重文件: {model_path}')
            cls._model = YOLO(model_path)
        return cls._model

    @staticmethod
    def _normalize_class_name(name: str) -> str:
        return str(name).strip().lower()

    @classmethod
    def _match_label(cls, class_name: str) -> str:
        name = cls._normalize_class_name(class_name)
        for key, aliases in CLASS_ALIAS_MAP.items():
            if name in [str(item).strip().lower() for item in aliases]:
                return key
        return 'unknown'

    @classmethod
    def parse_counts(cls, result):
        stats = {
            'correct_mask': 0,
            'no_mask': 0,
            'improper_mask': 0,
            'unknown': 0,
            'total_count': 0,
        }
        boxes = result.boxes
        if boxes is None or len(boxes) == 0:
            return stats

        cls_ids = boxes.cls.cpu().numpy().astype(int).tolist()
        names = result.names
        for cls_id in cls_ids:
            class_name = names.get(cls_id, cls_id)
            label = cls._match_label(class_name)
            if label == 'unknown':
                stats['unknown'] += 1
            else:
                stats[label] += 1
        stats['total_count'] = len(cls_ids)
        return stats

    @classmethod
    def detect_image(cls, image_path: str, result_dir: str):
        model = cls.get_model()
        start = time.time()
        results = model.predict(
            source=image_path,
            save=False,
            conf=current_app.config['CONFIDENCE'],
            verbose=False,
        )
        elapsed = round((time.time() - start) * 1000, 2)
        result = results[0]
        plotted = result.plot()

        save_path = os.path.join(result_dir, f'result_{os.path.basename(image_path)}')
        cv2.imwrite(save_path, plotted)

        stats = cls.parse_counts(result)
        stats['inference_time'] = elapsed
        stats['result_path'] = save_path
        return stats

    @staticmethod
    def _video_writer_candidates():
        candidates = []
        if os.name == 'nt':
            candidates.extend([
                ('mp4', 'avc1', '_h264', cv2.CAP_MSMF),
                ('mp4', 'H264', '_h264', cv2.CAP_MSMF),
            ])

        candidates.extend([
            ('webm', 'VP80', '', None),
            ('mp4', 'mp4v', '_mp4v', None),
        ])
        return candidates

    @classmethod
    def _create_video_writer(cls, video_path: str, result_dir: str, fps: float, width: int, height: int):
        source_stem = Path(video_path).stem
        attempted = []

        for ext, codec, suffix, api_preference in cls._video_writer_candidates():
            output_name = f'result_{source_stem}{suffix}.{ext}'
            output_path = os.path.join(result_dir, output_name)
            fourcc = cv2.VideoWriter_fourcc(*codec)
            if api_preference is None:
                writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            else:
                writer = cv2.VideoWriter(output_path, api_preference, fourcc, fps, (width, height))
            if writer.isOpened():
                return writer, output_path, codec

            attempted.append(f'{ext}/{codec}')
            writer.release()
            try:
                if os.path.exists(output_path) and os.path.getsize(output_path) == 0:
                    os.remove(output_path)
            except OSError:
                pass

        raise RuntimeError(f'无法创建结果视频文件，已尝试编码: {", ".join(attempted)}')

    @classmethod
    def detect_video(cls, video_path: str, result_dir: str):
        model = cls.get_model()
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError('无法打开视频文件')

        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

        if width <= 0 or height <= 0:
            cap.release()
            raise RuntimeError('无法读取视频尺寸，请确认视频文件未损坏')

        writer, output_path, output_codec = cls._create_video_writer(video_path, result_dir, fps, width, height)

        agg = {'correct_mask': 0, 'no_mask': 0, 'improper_mask': 0, 'unknown': 0, 'total_count': 0}
        processed_frames = 0
        infer_start = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            results = model.predict(source=frame, save=False, conf=current_app.config['CONFIDENCE'], verbose=False)
            result = results[0]
            plotted = result.plot()
            writer.write(plotted)
            stats = cls.parse_counts(result)
            for key in agg.keys():
                agg[key] += stats.get(key, 0)
            processed_frames += 1

        cap.release()
        writer.release()
        elapsed = round((time.time() - infer_start) * 1000, 2)
        avg_inference = round(elapsed / processed_frames, 2) if processed_frames else 0
        agg['frames'] = processed_frames
        agg['video_frames'] = total_frames
        agg['inference_time'] = avg_inference
        agg['result_path'] = output_path
        agg['result_video_codec'] = output_codec
        return agg

    @classmethod
    def detect_frame(cls, frame):
        model = cls.get_model()
        start = time.time()
        results = model.predict(source=frame, save=False, conf=current_app.config['CONFIDENCE'], verbose=False)
        result = results[0]
        plotted = result.plot()
        stats = cls.parse_counts(result)
        stats['inference_time'] = round((time.time() - start) * 1000, 2)
        return plotted, stats
