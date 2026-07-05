"""سحب العملاء المحتملين من نماذج Lead Ads وحفظهم في CSV.

الاستخدام:
    python -m examples.export_leads --list
    python -m examples.export_leads --form-id 1234567890 --out reports/leads.csv
"""

import argparse
import logging

from . import _bootstrap  # noqa: F401
from fbmarketing.leads import LeadsManager


def main() -> None:
    parser = argparse.ArgumentParser(description="تصدير العملاء المحتملين")
    parser.add_argument("--list", action="store_true", help="عرض النماذج المتاحة")
    parser.add_argument("--form-id", help="معرّف النموذج")
    parser.add_argument("--out", default="reports/leads.csv", help="مسار ملف CSV")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    manager = LeadsManager()

    if args.list:
        for form in manager.list_forms():
            print(f"{form.get('id')} — {form.get('name')} "
                  f"({form.get('leads_count', 0)} عميل)")
        return

    if not args.form_id:
        parser.error("حدّد --form-id أو استخدم --list لعرض النماذج.")

    count = manager.export_csv(args.form_id, args.out)
    print(f"✅ تم تصدير {count} عميلًا إلى {args.out}")


if __name__ == "__main__":
    main()
