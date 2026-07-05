"""نشر منشور نصي فورًا على الصفحة.

الاستخدام:
    python -m examples.publish_now --message "عرض اليوم: خصم ٢٠٪ 🎉"
    python -m examples.publish_now --message "زوروا متجرنا" --link https://example.com
"""

import argparse
import logging

from . import _bootstrap  # noqa: F401
from fbmarketing.scheduler import PostScheduler


def main() -> None:
    parser = argparse.ArgumentParser(description="نشر منشور نصي على صفحة فيسبوك")
    parser.add_argument("--message", required=True, help="نص المنشور")
    parser.add_argument("--link", help="رابط اختياري لإرفاقه")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")

    scheduler = PostScheduler()
    post_id = scheduler.publish_text(args.message, link=args.link)
    print(f"✅ تم النشر بنجاح. معرّف المنشور: {post_id}")


if __name__ == "__main__":
    main()
