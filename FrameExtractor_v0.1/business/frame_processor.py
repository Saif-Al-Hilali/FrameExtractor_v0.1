# business/frame_processor.py - معالجة الإطارات

import cv2
import os
from data.data_manager import DataManager
from data.config import *


class FrameProcessor:
    """معالجة الإطارات واستخراجها من الفيديو"""

    def __init__(self, callback=None):
        self.callback = callback
        self.is_running = True

    def update_progress(self, message, current=None, total=None):
        if self.callback:
            self.callback(message, current, total)
        else:
            print(message)

    def extract_frames(self, video_path, interval=30, max_frames=500):
        """استخراج إطارات من الفيديو وحفظها في raw_frames"""

        if not os.path.exists(video_path):
            self.update_progress(f"❌ الفيديو غير موجود")
            return []

        # تنظيف مجلد raw_frames
        DataManager.clear_folder(RAW_DIR)

        # اسم الفيديو بدون امتداد
        video_name = os.path.splitext(os.path.basename(video_path))[0]

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            self.update_progress(f"❌ لا يمكن فتح الفيديو")
            return []

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))

        self.update_progress(f"📹 معالجة: {os.path.basename(video_path)}")
        self.update_progress(f"   الإطارات: {total_frames} | FPS: {fps}")
        self.update_progress(f"   استخراج كل {interval} إطار | الحد: {max_frames}")

        frame_count = 0
        saved_count = 0
        extracted_images = []

        while self.is_running and frame_count < total_frames:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % interval == 0 and saved_count < max_frames:
                path = DataManager.save_frame(frame, saved_count, video_name)
                extracted_images.append(path)
                saved_count += 1

                if saved_count % 50 == 0:
                    self.update_progress(f"   ✅ {saved_count} صورة...")

            frame_count += 1

        cap.release()
        self.update_progress(f"✅ تم استخراج {saved_count} صورة")

        return extracted_images

    def stop(self):
        self.is_running = False