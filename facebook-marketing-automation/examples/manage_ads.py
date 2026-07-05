"""إدارة الحملات الإعلانية عبر Marketing API.

الاستخدام:
    python -m examples.manage_ads list
    python -m examples.manage_ads create --name "حملة الصيف" --objective OUTCOME_TRAFFIC
    python -m examples.manage_ads pause-weak --max-cpc 2.5
"""

import argparse
import logging

from . import _bootstrap  # noqa: F401
from fbmarketing.ads import AdsManager


def main() -> None:
    parser = argparse.ArgumentParser(description="إدارة الحملات الإعلانية")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="عرض كل الحملات")

    create = sub.add_parser("create", help="إنشاء حملة جديدة (متوقفة)")
    create.add_argument("--name", required=True)
    create.add_argument("--objective", required=True)

    weak = sub.add_parser("pause-weak", help="إيقاف الحملات مرتفعة التكلفة")
    weak.add_argument("--max-cpc", type=float, required=True)

    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    manager = AdsManager()

    if args.command == "list":
        for c in manager.list_campaigns():
            print(f"[{c.get('status')}] {c.get('id')} — {c.get('name')} ({c.get('objective')})")
    elif args.command == "create":
        cid = manager.create_campaign(args.name, args.objective)
        print(f"✅ تم إنشاء الحملة (متوقفة): {cid}")
        print("راجعها في مدير الإعلانات ثم فعّلها يدويًا.")
    elif args.command == "pause-weak":
        paused = manager.pause_underperforming(max_cpc=args.max_cpc)
        print(f"تم إيقاف {len(paused)} حملة: {paused}")


if __name__ == "__main__":
    main()
