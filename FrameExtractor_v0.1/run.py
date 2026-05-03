# run.py - تشغيل التطبيق مباشرة

import os
import sys

# إضافة المسار الرئيسي
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# تشغيل التطبيق
from presentation.ui_app import main

if __name__ == "__main__":
    main() 