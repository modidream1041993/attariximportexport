"""يضيف مجلد src إلى مسار البحث ليعمل تشغيل الأمثلة مباشرة دون تثبيت الحزمة."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
