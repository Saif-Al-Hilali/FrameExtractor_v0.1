# presentation/ui_app.py - واجهة مستخدم بسيطة ومضمونة
# (نسخة مع اختيار فيديو أو مجلد صور من أي مكان)

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import os
import sys
import shutil
import threading
from PIL import Image, ImageTk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.config import *
from data.data_manager import DataManager
from business.frame_processor import FrameProcessor
from business.classifier import ImageClassifier


class FrameExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Frame Extractor - YOLO")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1e1e2e')

        # متغيرات
        self.video_path = None
        self.images_folder = None
        self.classifier = None
        self.current_images = []

        # حجم عرض الصورة
        self.display_width = 650
        self.display_height = 450

        self.create_widgets()
        self.update_status("✅ اختر فيديو أو مجلد صور")

    def create_widgets(self):
        # الإطار الرئيسي
        main = tk.Frame(self.root, bg='#1e1e2e')
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ========== الأعلى: خيارات ==========
        top = tk.Frame(main, bg='#2a2a3a')
        top.pack(fill=tk.X, padx=5, pady=5)

        # زر اختيار فيديو
        self.video_btn = tk.Button(top, text="🎬 اختيار فيديو", command=self.select_video,
                                   bg='#27ae60', fg='white', font=('Arial', 10, 'bold'),
                                   padx=10, pady=5, cursor='hand2')
        self.video_btn.pack(side=tk.LEFT, padx=10, pady=10)

        # زر اختيار مجلد صور
        self.folder_btn = tk.Button(top, text="📁 اختيار مجلد صور", command=self.select_folder,
                                    bg='#3498db', fg='white', font=('Arial', 10, 'bold'),
                                    padx=10, pady=5, cursor='hand2')
        self.folder_btn.pack(side=tk.LEFT, padx=10, pady=10)

        # إعدادات إضافية (تظهر عند اختيار فيديو)
        self.settings_frame = tk.Frame(top, bg='#2a2a3a')
        self.settings_frame.pack(side=tk.LEFT, padx=20)

        tk.Label(self.settings_frame, text="الفاصل:", bg='#2a2a3a', fg='white').pack(side=tk.LEFT)
        self.interval_entry = tk.Entry(self.settings_frame, width=5)
        self.interval_entry.insert(0, "30")
        self.interval_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(self.settings_frame, text="الحد:", bg='#2a2a3a', fg='white').pack(side=tk.LEFT, padx=5)
        self.max_entry = tk.Entry(self.settings_frame, width=5)
        self.max_entry.insert(0, "500")
        self.max_entry.pack(side=tk.LEFT)

        # زر البدء
        self.start_btn = tk.Button(top, text="▶️ استخراج وتصنيف", command=self.start_processing,
                                   bg='#e67e22', fg='white', font=('Arial', 10, 'bold'),
                                   padx=15, pady=5, state=tk.DISABLED, cursor='hand2')
        self.start_btn.pack(side=tk.RIGHT, padx=10, pady=10)

        # ========== معلومات الملف المختار ==========
        self.info_label = tk.Label(main, text="", bg='#1e1e2e', fg='#f39c12', font=('Arial', 9))
        self.info_label.pack(pady=5)

        # ========== عرض الصورة ==========
        image_frame = tk.Frame(main, bg='#0f0f15', bd=2, relief=tk.SUNKEN)
        image_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.image_label = tk.Label(image_frame, bg='#0f0f15')
        self.image_label.pack(expand=True)

        self.progress_label = tk.Label(main, text="", bg='#1e1e2e', fg='#888')
        self.progress_label.pack(pady=5)

        # ========== أزرار التصنيف ==========
        btn_frame = tk.Frame(main, bg='#1e1e2e')
        btn_frame.pack(pady=10)

        self.good_btn = tk.Button(btn_frame, text="✅ GOOD (a)", command=self.mark_good,
                                  bg='#2ecc71', fg='white', font=('Arial', 11, 'bold'),
                                  width=12, height=1, state=tk.DISABLED, cursor='hand2')
        self.good_btn.pack(side=tk.LEFT, padx=10)

        self.bad_btn = tk.Button(btn_frame, text="❌ BAD (d)", command=self.mark_bad,
                                 bg='#e74c3c', fg='white', font=('Arial', 11, 'bold'),
                                 width=12, height=1, state=tk.DISABLED, cursor='hand2')
        self.bad_btn.pack(side=tk.LEFT, padx=10)

        self.skip_btn = tk.Button(btn_frame, text="⏭️ SKIP (s)", command=self.mark_skip,
                                  bg='#f39c12', fg='white', font=('Arial', 11, 'bold'),
                                  width=12, height=1, state=tk.DISABLED, cursor='hand2')
        self.skip_btn.pack(side=tk.LEFT, padx=10)

        # ========== إحصائيات ==========
        self.stats_label = tk.Label(main, text="✅ GOOD: 0   ❌ BAD: 0   ⏭️ SKIP: 0",
                                    bg='#1e1e2e', fg='white')
        self.stats_label.pack(pady=5)

        self.status_label = tk.Label(main, text="", bg='#1e1e2e', fg='#888')
        self.status_label.pack(pady=5)

        # شريط تقدم
        self.progress = ttk.Progressbar(main, length=500, mode='indeterminate')
        self.progress.pack(pady=5)

        # ربط المفاتيح
        self.root.bind('<a>', lambda e: self.mark_good())
        self.root.bind('<d>', lambda e: self.mark_bad())
        self.root.bind('<s>', lambda e: self.mark_skip())
        self.root.bind('<Right>', lambda e: self.next_image())

    def update_status(self, msg):
        self.status_label.config(text=msg)
        self.root.update()

    def select_video(self):
        path = filedialog.askopenfilename(title="اختر فيديو", filetypes=[("MP4", "*.mp4"), ("All", "*.*")])
        if path:
            self.video_path = path
            self.images_folder = None
            self.info_label.config(text=f"🎬 فيديو: {os.path.basename(path)}")
            self.start_btn.config(state=tk.NORMAL)
            self.update_status("✅ تم اختيار الفيديو. اضغط استخراج")

    def select_folder(self):
        path = filedialog.askdirectory(title="اختر مجلد صور")
        if path:
            self.images_folder = path
            self.video_path = None

            # عدد الصور
            exts = ('.jpg', '.jpeg', '.png', '.bmp')
            count = len([f for f in os.listdir(path) if f.lower().endswith(exts)])

            self.info_label.config(text=f"📁 مجلد: {os.path.basename(path)} - {count} صورة")
            self.start_btn.config(state=tk.NORMAL if count > 0 else tk.DISABLED)
            self.update_status(f"✅ تم اختيار المجلد - {count} صورة")

    def start_processing(self):
        # تنظيف المجلدات
        DataManager.clear_folder(RAW_DIR)
        DataManager.clear_folder(GOOD_DIR)
        DataManager.clear_folder(BAD_DIR)

        self.current_images = []

        # حالة: فيديو
        if self.video_path:
            try:
                interval = int(self.interval_entry.get())
                max_frames = int(self.max_entry.get())
            except:
                messagebox.showerror("خطأ", "أدخل أرقام صحيحة")
                return

            self.start_btn.config(state=tk.DISABLED)
            self.progress.start()
            self.update_status("⏳ جاري استخراج الإطارات...")

            thread = threading.Thread(target=self.extract_from_video, args=(interval, max_frames))
            thread.start()

        # حالة: مجلد صور
        elif self.images_folder:
            self.update_status("⏳ جاري نسخ الصور...")

            exts = ('.jpg', '.jpeg', '.png', '.bmp')
            for f in os.listdir(self.images_folder):
                if f.lower().endswith(exts):
                    src = os.path.join(self.images_folder, f)
                    dst = os.path.join(RAW_DIR, f)
                    shutil.copy2(src, dst)
                    self.current_images.append(dst)

            self.update_status(f"✅ تم استيراد {len(self.current_images)} صورة")
            self.start_classification()

    def extract_from_video(self, interval, max_frames):
        cap = cv2.VideoCapture(self.video_path)
        video_name = os.path.splitext(os.path.basename(self.video_path))[0]

        frame_count = 0
        saved = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % interval == 0 and saved < max_frames:
                name = f"{video_name}_frame_{saved:06d}.jpg"
                path = os.path.join(RAW_DIR, name)
                cv2.imwrite(path, frame)
                self.current_images.append(path)
                saved += 1

                if saved % 50 == 0:
                    self.root.after(0, lambda: self.update_status(f"   ✅ {saved} صورة..."))

            frame_count += 1

        cap.release()
        self.root.after(0, lambda: self.update_status(f"✅ تم استخراج {saved} صورة"))
        self.root.after(0, self.start_classification)
        self.root.after(0, lambda: self.progress.stop())
        self.root.after(0, lambda: self.start_btn.config(state=tk.NORMAL))

    def start_classification(self):
        if not self.current_images:
            messagebox.showwarning("تنبيه", "لا توجد صور للتصنيف")
            return

        self.classifier = ImageClassifier(self.current_images)

        self.good_btn.config(state=tk.NORMAL)
        self.bad_btn.config(state=tk.NORMAL)
        self.skip_btn.config(state=tk.NORMAL)
        self.start_btn.config(state=tk.DISABLED)

        self.display_current_image()
        self.update_status("🎯 تصنيف: GOOD(a) / BAD(d) / SKIP(s)")

    def display_current_image(self):
        img_path = self.classifier.get_current_image()
        if not img_path:
            self.finish_classification()
            return

        img = cv2.imread(img_path)
        if img is None:
            self.next_image()
            return

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w = img.shape[:2]
        ratio = min(self.display_width / w, self.display_height / h)
        new = (int(w * ratio), int(h * ratio))
        img = cv2.resize(img, new)

        photo = ImageTk.PhotoImage(Image.fromarray(img))
        self.image_label.config(image=photo)
        self.image_label.image = photo

        cur, total = self.classifier.get_progress()
        self.progress_label.config(text=f"صورة {cur + 1} من {total}")

    def next_image(self):
        if self.classifier and not self.classifier.is_complete():
            self.classifier.skip()
            self.update_stats()
            self.display_current_image()

    def mark_good(self):
        if self.classifier and self.classifier.classify_good():
            self.update_stats()
            self.display_current_image()

    def mark_bad(self):
        if self.classifier and self.classifier.classify_bad():
            self.update_stats()
            self.display_current_image()

    def mark_skip(self):
        if self.classifier and self.classifier.skip():
            self.update_stats()
            self.display_current_image()

    def update_stats(self):
        if self.classifier:
            s = self.classifier.get_stats()
            self.stats_label.config(text=f"✅ GOOD: {s['good']}   ❌ BAD: {s['bad']}   ⏭️ SKIP: {s['skip']}")

    def finish_classification(self):
        self.good_btn.config(state=tk.DISABLED)
        self.bad_btn.config(state=tk.DISABLED)
        self.skip_btn.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.NORMAL)

        s = self.classifier.get_stats()
        self.progress_label.config(text="✅ اكتمل التصنيف!")

        messagebox.showinfo("اكتمل", f"✅ GOOD: {s['good']}\n❌ BAD: {s['bad']}\n⏭️ SKIP: {s['skip']}")


def main():
    root = tk.Tk()
    app = FrameExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()