"""جدولة منشور (نصي أو بصورة) في وقت مستقبلي.

الاستخدام:
    python -m examples.schedule_post --message "منتج جديد" --at "2026-07-10 18:00"
    python -m examples.schedule_post --message "تخفيضات" --image ./ad.jpg --at "2026-07-10 18:00"
"""

import argparse
import logging
from datetime import datetime

from . import _bootstrap  # noqa: F401
from fbmarketing.scheduler import PostScheduler


def main() -> None:
    parser = argparse.ArgumentParser(description="جدولة منشور على صفحة فيسبوك")
    parser.add_argument("--message", required=True, help="نص المنشور")
    parser.add_argument("--image", help="مسار صورة اختيارية (للنشر الفوري بصورة)")
    parser.add_argument("--at", help='وقت الجدولة بصيغة "YYYY-MM-DD HH:MM"')
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    scheduler = PostScheduler()

    if args.image:
        # ملاحظة: جدولة الصور تحتاج رفعها كـ unpublished ثم ربطها بالمنشور؛
        # هنا ننشر الصورة فورًا للتبسيط.
        post_id = scheduler.publish_photo(args.image, caption=args.message)
        print(f"✅ تم نشر الصورة. المعرّف: {post_id}")
        return

    if not args.at:
        parser.error("يجب تحديد --at لوقت الجدولة عند عدم استخدام صورة.")

    when = datetime.strptime(args.at, "%Y-%m-%d %H:%M")
    post_id = scheduler.schedule_post(args.message, when)
    print(f"✅ تمت الجدولة للوقت {when}. المعرّف: {post_id}")


if __name__ == "__main__":
    main()
