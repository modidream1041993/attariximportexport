"""سحب بيانات العملاء المحتملين من نماذج Lead Ads وحفظها.

يتطلب صلاحية `leads_retrieval` و `pages_manage_ads`.
"""

from __future__ import annotations

import csv
import logging
from pathlib import Path

from .client import FacebookClient

logger = logging.getLogger("fbmarketing")


class LeadsManager:
    def __init__(self, client: FacebookClient | None = None):
        self.client = client or FacebookClient()
        self.page_id = self.client.settings.page_id

    def list_forms(self) -> list[dict]:
        """يعيد نماذج جمع العملاء (Lead Gen Forms) المرتبطة بالصفحة."""
        return list(
            self.client.paginate(
                f"{self.page_id}/leadgen_forms",
                fields="id,name,status,leads_count",
            )
        )

    def fetch_leads(self, form_id: str) -> list[dict]:
        """يسحب كل العملاء المسجّلين في نموذج معيّن، بصيغة مبسّطة."""
        leads: list[dict] = []
        for lead in self.client.paginate(
            f"{form_id}/leads", fields="id,created_time,field_data"
        ):
            record = {"id": lead.get("id"), "created_time": lead.get("created_time")}
            for field in lead.get("field_data", []):
                name = field.get("name", "")
                values = field.get("values", [])
                record[name] = values[0] if values else ""
            leads.append(record)
        return leads

    def export_csv(self, form_id: str, output_path: str | Path) -> int:
        """يسحب العملاء ويحفظهم في ملف CSV. يعيد عدد السجلات."""
        leads = self.fetch_leads(form_id)
        if not leads:
            logger.info("لا يوجد عملاء في النموذج %s", form_id)
            return 0

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames: list[str] = []
        for lead in leads:
            for key in lead:
                if key not in fieldnames:
                    fieldnames.append(key)

        with path.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leads)

        logger.info("تم حفظ %s عميلًا في %s", len(leads), path)
        return len(leads)
