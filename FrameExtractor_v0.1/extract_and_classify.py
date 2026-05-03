# extract_and_classify.py - استخراج وتصنيف الإطارات

import cv2
import os
import shutil

# ============================================
# الإعدادات
# ============================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# المجلدات
VIDEOS_DIR = os.path.join(BASE_DIR, "videos")
DATA_DIR = os.path.join(BASE_DIR, "data")
EXTRACTED_DIR = os.path.join(DATA_DIR, "extracted_frames")

# مجلدات الصور داخل extracted_frames
RAW_DIR = os.path.join(EXTRACTED_DIR, "raw_frames")  # الصور الخام
GOOD_DIR = os.path.join(EXTRACTED_DIR, "good_frames")  # ✅ الصور الجيدة
BAD_DIR = os.path.join(EXTRACTED_DIR, "bad_frames")  # ❌ الصور المرفوضة

# إعدادات الاستخراج
DEFAULT_INTERVAL = 30
DEFAULT_MAX_FRAMES = 500

# إنشاء المجلدات
for folder in [VIDEOS_DIR, DATA_DIR, EXTRACTED_DIR, RAW_DIR, GOOD_DIR, BAD_DIR]:
    os.makedirs(folder, exist_ok=True)

print("✅ تم تحميل الإعدادات")
print(f"📁 مجلد الفيديوهات: {VIDEOS_DIR}")
print(f"📁 مجلد الصور الرئيسي: {EXTRACTED_DIR}")
print(f"   ├── raw_frames/     (الصور الخام)")
print(f"   ├── good_frames/    (✅ الصور الجيدة)")
print(f"   └── bad_frames/     (❌ الصور المرفوضة)")


# ============================================
# الجزء 1: استخراج الإطارات
# ============================================

def extract_frames(video_path, interval=30, max_frames=500):
    """استخراج إطارات من الفيديو وحفظها في raw_frames"""

    if not os.path.exists(video_path):
        print(f"❌ الفيديو غير موجود: {video_path}")
        return []

    # تنظيف مجلد raw_frames
    for f in os.listdir(RAW_DIR):
        os.remove(os.path.join(RAW_DIR, f))

    video_name = os.path.splitext(os.path.basename(video_path))[0]

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ لا يمكن فتح الفيديو")
        return []

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))

    print(f"\n📹 معالجة: {os.path.basename(video_path)}")
    print(f"   الإطارات: {total_frames} | FPS: {fps}")
    print(f"   استخراج كل {interval} إطار | الحد: {max_frames}")

    frame_count = 0
    saved_count = 0
    extracted = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % interval == 0 and saved_count < max_frames:
            filename = f"{video_name}_frame_{saved_count:06d}.jpg"
            path = os.path.join(RAW_DIR, filename)
            cv2.imwrite(path, frame)
            extracted.append(path)
            saved_count += 1

            if saved_count % 50 == 0:
                print(f"   ✅ {saved_count} صورة...")

        frame_count += 1

    cap.release()
    print(f"✅ تم استخراج {saved_count} صورة")
    return extracted


# ============================================
# الجزء 2: تصنيف الصور
# ============================================

def classify_images(images):
    """عرض الصور للتصنيف (good / bad)"""

    if not images:
        print("❌ لا توجد صور للتصنيف")
        return

    # تنظيف مجلدي good و bad
    for f in os.listdir(GOOD_DIR):
        os.remove(os.path.join(GOOD_DIR, f))
    for f in os.listdir(BAD_DIR):
        os.remove(os.path.join(BAD_DIR, f))

    total = len(images)
    good_count = 0
    bad_count = 0
    skip_count = 0

    print("\n" + "=" * 60)
    print("📸 تصنيف الصور")
    print("=" * 60)
    print(f"📊 عدد الصور: {total}")
    print("""
    🎮 التعليمات:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        1  أو  g  → ✅ GOOD (صورة جيدة)
        2  أو  b  → ❌ BAD (صورة سيئة)
        3  أو  s  → ⏭️ SKIP (تخطي)
        q        → 🚪 خروج
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)

    input("اضغط Enter لبدء التصنيف...")

    for i, img_path in enumerate(images):
        img_name = os.path.basename(img_path)
        img = cv2.imread(img_path)

        if img is None:
            print(f"⚠️ لا يمكن قراءة: {img_name} - تخطي")
            skip_count += 1
            continue

        # تكبير الصورة إذا كانت كبيرة
        h, w = img.shape[:2]
        if w > 1000:
            scale = 1000 / w
            new_w = int(w * scale)
            new_h = int(h * scale)
            img = cv2.resize(img, (new_w, new_h))

        cv2.imshow(f"صورة {i + 1}/{total} - (g=good, b=bad, s=skip, q=quit)", img)

        while True:
            key = cv2.waitKey(0) & 0xFF

            # Good
            if key == ord('1') or key == ord('g'):
                dest = os.path.join(GOOD_DIR, img_name)
                shutil.copy(img_path, dest)
                good_count += 1
                print(f"✅ [{i + 1}/{total}] {img_name} → GOOD")
                break

            # Bad
            elif key == ord('2') or key == ord('b'):
                dest = os.path.join(BAD_DIR, img_name)
                shutil.copy(img_path, dest)
                bad_count += 1
                print(f"❌ [{i + 1}/{total}] {img_name} → BAD")
                break

            # Skip
            elif key == ord('3') or key == ord('s'):
                skip_count += 1
                print(f"⏭️ [{i + 1}/{total}] {img_name} → SKIP")
                break

            # Quit
            elif key == ord('q'):
                print("\n🚪 تم الخروج")
                cv2.destroyAllWindows()
                print_summary(good_count, bad_count, skip_count, total)
                return

        cv2.destroyAllWindows()

    cv2.destroyAllWindows()
    print_summary(good_count, bad_count, skip_count, total)


def print_summary(good, bad, skip, total):
    """طباعة الملخص"""
    print("\n" + "=" * 60)
    print("📊 ملخص التصنيف")
    print("=" * 60)
    print(f"   ✅ GOOD: {good} صورة")
    print(f"   ❌ BAD: {bad} صورة")
    print(f"   ⏭️ SKIP: {skip} صورة")
    print(f"   📁 تم معالجة: {good + bad + skip}/{total}")
    print(f"\n📁 GOOD保存在: {GOOD_DIR}")
    print(f"📁 BAD保存在: {BAD_DIR}")

    if good > 0:
        print(f"\n🎯 يمكنك الآن استخدام الصور الجيدة للتدريب!")


# ============================================
# قائمة الفيديوهات
# ============================================

def list_videos():
    videos = []
    for f in os.listdir(VIDEOS_DIR):
        if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
            videos.append(f)
    return videos


# ============================================
# الواجهة الرئيسية
# ============================================

def main():
    print("=" * 60)
    print("🎬 أداة استخراج وتصنيف الإطارات")
    print("=" * 60)
    print(f"📁 مجلد الفيديوهات: {VIDEOS_DIR}")
    print(f"📁 مجلد الصور الرئيسي: {EXTRACTED_DIR}")
    print(f"   ├── raw_frames/     (الصور الخام)")
    print(f"   ├── good_frames/    (✅ الصور الجيدة)")
    print(f"   └── bad_frames/     (❌ الصور المرفوضة)")
    print("=" * 60)

    # فحص الفيديوهات
    if not os.path.exists(VIDEOS_DIR):
        os.makedirs(VIDEOS_DIR, exist_ok=True)
        print(f"\n📁 تم إنشاء مجلد الفيديوهات: {VIDEOS_DIR}")
        print("   الرجاء وضع ملفات الفيديو فيه ثم أعد التشغيل")
        input("\nاضغط Enter للخروج...")
        return

    videos = list_videos()
    if not videos:
        print(f"\n❌ لا توجد فيديوهات في مجلد: {VIDEOS_DIR}")
        print("   الرجاء وضع ملفات الفيديو فيه ثم أعد التشغيل")
        input("\nاضغط Enter للخروج...")
        return

    # عرض الفيديوهات
    print("\n📹 الفيديوهات المتاحة:")
    for i, v in enumerate(videos, 1):
        video_path = os.path.join(VIDEOS_DIR, v)
        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        print(f"   {i}. {v} ({size_mb:.1f} MB)")

    # اختيار الفيديو
    while True:
        try:
            choice = input("\nاختر رقم الفيديو (أو q للخروج): ").strip()
            if choice.lower() == 'q':
                return

            idx = int(choice) - 1
            if 0 <= idx < len(videos):
                video_path = os.path.join(VIDEOS_DIR, videos[idx])
                break
            else:
                print(f"❌ رقم غير صحيح. اختر من 1 إلى {len(videos)}")
        except ValueError:
            print("❌ يرجى إدخال رقم صحيح")

    # إعدادات الاستخراج
    print("\n⚙️ إعدادات الاستخراج:")

    interval = input(f"   الفاصل (كل كم إطار؟ Enter={DEFAULT_INTERVAL}): ").strip()
    interval = int(interval) if interval else DEFAULT_INTERVAL

    max_frames = input(f"   الحد الأقصى للصور؟ Enter={DEFAULT_MAX_FRAMES}): ").strip()
    max_frames = int(max_frames) if max_frames else DEFAULT_MAX_FRAMES

    # استخراج الإطارات
    print("\n" + "=" * 60)
    print("الخطوة 1: استخراج الإطارات")
    print("=" * 60)

    images = extract_frames(video_path, interval, max_frames)

    if not images:
        print("❌ لم يتم استخراج أي صور")
        input("\nاضغط Enter للخروج...")
        return

    # تصنيف الصور
    print("\n" + "=" * 60)
    print("الخطوة 2: تصنيف الصور")
    print("=" * 60)

    classify_now = input(f"\n✅ تم استخراج {len(images)} صورة\nهل تريد تصنيفها الآن؟ (y/n): ").strip().lower()

    if classify_now == 'y':
        classify_images(images)
    else:
        print(f"\n📁 الصور الخام في: {RAW_DIR}")
        print("   يمكنك تصنيفها لاحقاً بتشغيل البرنامج مرة أخرى")

    print("\n🎉 اكتمل!")
    input("\nاضغط Enter للخروج...")


if __name__ == "__main__":
    main()