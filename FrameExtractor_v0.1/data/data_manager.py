# data/data_manager.py - إدارة الملفات والمجلدات

import os
import shutil
import cv2
from datetime import datetime
from .config import *


class DataManager:
    """إدارة الوصول إلى البيانات"""

    @staticmethod
    def ensure_directories():
        """التأكد من وجود المجلدات"""
        for folder in [RAW_DIR, GOOD_DIR, BAD_DIR, LOGS_DIR]:
            os.makedirs(folder, exist_ok=True)

    @staticmethod
    def clear_folder(folder_path):
        """تفريغ مجلد"""
        if os.path.exists(folder_path):
            for f in os.listdir(folder_path):
                try:
                    os.remove(os.path.join(folder_path, f))
                except:
                    pass

    @staticmethod
    def save_frame(frame, frame_number, video_name):
        """حفظ إطار كصورة في raw_frames"""
        filename = f"{video_name}_frame_{frame_number:06d}{IMAGE_EXTENSION}"
        path = os.path.join(RAW_DIR, filename)
        cv2.imwrite(path, frame, [cv2.IMWRITE_JPEG_QUALITY, IMAGE_QUALITY])
        return path

    @staticmethod
    def move_to_good(source_path):
        """نسخ الصورة إلى مجلد good_frames"""
        os.makedirs(GOOD_DIR, exist_ok=True)
        dest = os.path.join(GOOD_DIR, os.path.basename(source_path))
        shutil.copy(source_path, dest)
        return dest

    @staticmethod
    def move_to_bad(source_path):
        """نسخ الصورة إلى مجلد bad_frames"""
        os.makedirs(BAD_DIR, exist_ok=True)
        dest = os.path.join(BAD_DIR, os.path.basename(source_path))
        shutil.copy(source_path, dest)
        return dest

    @staticmethod
    def get_all_frames():
        """الحصول على قائمة جميع الصور في raw_frames"""
        images = []
        for f in os.listdir(RAW_DIR):
            if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                images.append(os.path.join(RAW_DIR, f))
        return sorted(images)

    @staticmethod
    def clear_classification_folders():
        """تفريغ مجلدي good و bad"""
        DataManager.clear_folder(GOOD_DIR)
        DataManager.clear_folder(BAD_DIR)

    @staticmethod
    def log_message(message, log_file=None):
        """تسجيل رسالة"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        print(log_entry)

        if log_file:
            os.makedirs(LOGS_DIR, exist_ok=True)
            with open(os.path.join(LOGS_DIR, log_file), 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")

    @staticmethod
    def get_video_list():
        """الحصول على قائمة الفيديوهات"""
        videos = []
        for f in os.listdir(VIDEOS_DIR):
            if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                videos.append(f)
        return videos