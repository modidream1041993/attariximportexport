"""إدارة الحملات الإعلانية عبر Facebook Marketing API.

يتطلب حساب إعلاني (Ad Account) وصلاحية `ads_management`.
تُنشأ الحملات في حالة PAUSED افتراضيًا كإجراء أمان — فعّلها يدويًا بعد المراجعة.
"""

from __future__ import annotations

import logging

from .client import FacebookClient

logger = logging.getLogger("fbmarketing")

VALID_OBJECTIVES = {
    "OUTCOME_TRAFFIC",
    "OUTCOME_ENGAGEMENT",
    "OUTCOME_LEADS",
    "OUTCOME_SALES",
    "OUTCOME_AWARENESS",
    "OUTCOME_APP_PROMOTION",
}


class AdsManager:
    def __init__(self, client: FacebookClient | None = None):
        self.client = client or FacebookClient()
        self.ad_account_id = self.client.settings.ad_account_id
        if not self.ad_account_id:
            raise RuntimeError("لم يتم ضبط FB_AD_ACCOUNT_ID في ملف .env")

    def create_campaign(self, name: str, objective: str, *,
                        status: str = "PAUSED") -> str:
        """ينشئ حملة إعلانية (متوقفة افتراضيًا). يعيد معرّف الحملة."""
        if objective not in VALID_OBJECTIVES:
            raise ValueError(
                f"هدف غير صالح: {objective}. المتاح: {', '.join(sorted(VALID_OBJECTIVES))}"
            )
        result = self.client.post(
            f"{self.ad_account_id}/campaigns",
            data={
                "name": name,
                "objective": objective,
                "status": status,
                "special_ad_categories": "[]",
            },
        )
        campaign_id = result.get("id", "")
        logger.info("تم إنشاء الحملة %s (%s)", campaign_id, status)
        return campaign_id

    def list_campaigns(self) -> list[dict]:
        return list(
            self.client.paginate(
                f"{self.ad_account_id}/campaigns",
                fields="id,name,objective,status,daily_budget",
            )
        )

    def set_campaign_status(self, campaign_id: str, status: str) -> bool:
        """تفعيل/إيقاف حملة. status = ACTIVE أو PAUSED."""
        if status not in ("ACTIVE", "PAUSED"):
            raise ValueError("الحالة يجب أن تكون ACTIVE أو PAUSED")
        result = self.client.post(campaign_id, data={"status": status})
        return bool(result.get("success", True))

    def campaign_insights(self, campaign_id: str, *,
                          date_preset: str = "last_7d") -> dict:
        """يعيد مؤشرات أداء الحملة (إنفاق، وصول، نقرات، تكلفة النتيجة)."""
        result = self.client.get(
            f"{campaign_id}/insights",
            fields="spend,reach,impressions,clicks,cpc,ctr,cost_per_result",
            date_preset=date_preset,
        )
        data = result.get("data", [])
        return data[0] if data else {}

    def pause_underperforming(self, *, max_cpc: float,
                              date_preset: str = "last_7d") -> list[str]:
        """يوقف الحملات التي تجاوزت تكلفة نقرة معيّنة. يعيد قائمة المُوقفة."""
        paused: list[str] = []
        for campaign in self.list_campaigns():
            if campaign.get("status") != "ACTIVE":
                continue
            insights = self.campaign_insights(campaign["id"], date_preset=date_preset)
            cpc = float(insights.get("cpc", 0) or 0)
            if cpc > max_cpc:
                self.set_campaign_status(campaign["id"], "PAUSED")
                paused.append(campaign["id"])
                logger.info("تم إيقاف الحملة %s (CPC=%.2f)", campaign["id"], cpc)
        return paused
