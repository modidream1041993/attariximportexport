"""تحميل الإعدادات من متغيرات البيئة (ملف .env)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """إعدادات التطبيق مقروءة من متغيرات البيئة."""

    page_access_token: str
    page_id: str
    api_version: str = "v19.0"
    ad_account_id: str | None = None
    app_secret: str | None = None
    verify_token: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("FB_PAGE_ACCESS_TOKEN", "").strip()
        page_id = os.getenv("FB_PAGE_ID", "").strip()

        missing = [
            name
            for name, value in (
                ("FB_PAGE_ACCESS_TOKEN", token),
                ("FB_PAGE_ID", page_id),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "متغيرات البيئة الناقصة: "
                + ", ".join(missing)
                + ". انسخ .env.example إلى .env واملأ القيم."
            )

        return cls(
            page_access_token=token,
            page_id=page_id,
            api_version=os.getenv("FB_API_VERSION", "v19.0").strip(),
            ad_account_id=(os.getenv("FB_AD_ACCOUNT_ID") or "").strip() or None,
            app_secret=(os.getenv("FB_APP_SECRET") or "").strip() or None,
            verify_token=(os.getenv("FB_VERIFY_TOKEN") or "").strip() or None,
        )
