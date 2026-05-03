# data/config.py - الإعدادات والمسارات

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# مجلد البيانات الرئيسي
DATA_DIR = os.path.join(BASE_DIR, "data")
EXTRACTED_DIR = os.path.join(DATA_DIR, "extracted_frames")

# مجلدات الصور داخل extracted_frames
RAW_DIR = os.path.join(EXTRACTED_DIR, "raw_frames")
GOOD_DIR = os.path.join(EXTRACTED_DIR, "good_frames")
BAD_DIR = os.path.join(EXTRACTED_DIR, "bad_frames")

# مجلدات أخرى
VIDEOS_DIR = os.path.join(BASE_DIR, "videos")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# إعدادات الاستخراج
DEFAULT_INTERVAL = 30
DEFAULT_MAX_FRAMES = 500
IMAGE_EXTENSION = ".jpg"
IMAGE_QUALITY = 95

# إنشاء المجلدات
for folder in [DATA_DIR, EXTRACTED_DIR, RAW_DIR, GOOD_DIR, BAD_DIR, VIDEOS_DIR, LOGS_DIR]:
    os.makedirs(folder, exist_ok=True)

print("✅ تم تحميل الإعدادات")
print(f"📁 مجلد الفيديوهات: {VIDEOS_DIR}")
print(f"📁 مجلد الصور: {EXTRACTED_DIR}")
print(f"   ├── raw_frames/")
print(f"   ├── good_frames/")
print(f"   └── bad_frames/")