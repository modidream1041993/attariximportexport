"""تقرير أداء الصفحة لآخر ٧ أيام + أفضل المنشورات.

الاستخدام:
    python -m examples.weekly_report
    python -m examples.weekly_report --days 30
"""

import argparse
import logging

from . import _bootstrap  # noqa: F401
from fbmarketing.analytics import Analytics


def main() -> None:
    parser = argparse.ArgumentParser(description="تقرير أداء صفحة فيسبوك")
    parser.add_argument("--days", type=int, default=7, help="عدد الأيام (افتراضي 7)")
    parser.add_argument("--top", type=int, default=5, help="عدد أفضل المنشورات")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING)
    analytics = Analytics()

    report = analytics.page_report(days=args.days)
    print(report.to_text())

    print("\nأفضل المنشورات تفاعلًا:")
    print("-" * 40)
    for i, post in enumerate(analytics.top_posts(limit=args.top), 1):
        print(f"{i}. [{post['engagement']} تفاعل] {post['message']}...")


if __name__ == "__main__":
    main()
