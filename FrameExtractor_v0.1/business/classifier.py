# business/classifier.py - تصنيف الصور (Good/Bad)

from data.data_manager import DataManager


class ImageClassifier:
    """تصنيف الصور إلى Good أو Bad"""

    def __init__(self, images_list):
        self.images = images_list
        self.total = len(images_list)
        self.current_index = 0
        self.good_count = 0
        self.bad_count = 0
        self.skip_count = 0

    def get_current_image(self):
        """الحصول على الصورة الحالية"""
        if self.current_index < self.total:
            return self.images[self.current_index]
        return None

    def get_progress(self):
        """الحصول على تقدم التصنيف"""
        return self.current_index, self.total

    def classify_good(self):
        """تصنيف الصورة الحالية كـ Good"""
        if self.current_index >= self.total:
            return False

        img_path = self.images[self.current_index]
        DataManager.move_to_good(img_path)
        self.good_count += 1
        self.current_index += 1
        return True

    def classify_bad(self):
        """تصنيف الصورة الحالية كـ Bad"""
        if self.current_index >= self.total:
            return False

        img_path = self.images[self.current_index]
        DataManager.move_to_bad(img_path)
        self.bad_count += 1
        self.current_index += 1
        return True

    def skip(self):
        """تخطي الصورة الحالية"""
        if self.current_index >= self.total:
            return False

        self.skip_count += 1
        self.current_index += 1
        return True

    def get_stats(self):
        """الحصول على إحصائيات التصنيف"""
        return {
            'good': self.good_count,
            'bad': self.bad_count,
            'skip': self.skip_count,
            'total': self.total,
            'remaining': self.total - self.current_index
        }

    def is_complete(self):
        """هل اكتمل التصنيف؟"""
        return self.current_index >= self.total