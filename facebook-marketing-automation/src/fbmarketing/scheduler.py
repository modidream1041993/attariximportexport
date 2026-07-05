"""نشر وجدولة المنشورات على صفحة فيسبوك.

يعتمد على نقطة النهاية الرسمية `/{page-id}/feed` و `/{page-id}/photos`.
جدولة فيسبوك المدمجة تتطلب أن يكون الوقت بين 10 دقائق و 75 يومًا من الآن.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

from .client import FacebookClient

logger = logging.getLogger("fbmarketing")

MIN_SCHEDULE_SECONDS = 10 * 60          # 10 دقائق
MAX_SCHEDULE_SECONDS = 75 * 24 * 3600   # 75 يومًا


class PostScheduler:
    def __init__(self, client: FacebookClient | None = None):
        self.client = client or FacebookClient()
        self.page_id = self.client.settings.page_id

    def publish_text(self, message: str, *, link: str | None = None) -> str:
        """ينشر منشورًا نصيًا (مع رابط اختياري) فورًا. يعيد معرّف المنشور."""
        data: dict[str, str] = {"message": message}
        if link:
            data["link"] = link
        result = self.client.post(f"{self.page_id}/feed", data=data)
        post_id = result.get("id", "")
        logger.info("تم النشر: %s", post_id)
        return post_id

    def publish_photo(self, image_path: str | Path, *, caption: str = "") -> str:
        """ينشر صورة مع تعليق. يعيد معرّف المنشور."""
        path = Path(image_path)
        if not path.is_file():
            raise FileNotFoundError(f"الصورة غير موجودة: {path}")
        with path.open("rb") as fh:
            result = self.client.post(
                f"{self.page_id}/photos",
                data={"caption": caption},
                files={"source": fh},
            )
        return result.get("post_id") or result.get("id", "")

    def schedule_post(self, message: str, when: datetime, *,
                      link: str | None = None) -> str:
        """يجدول منشورًا نصيًا في وقت مستقبلي (باستخدام جدولة فيسبوك المدمجة)."""
        publish_time = self._validate_time(when)
        data = {
            "message": message,
            "published": "false",
            "scheduled_publish_time": str(publish_time),
        }
        if link:
            data["link"] = link
        result = self.client.post(f"{self.page_id}/feed", data=data)
        post_id = result.get("id", "")
        logger.info("تمت جدولة المنشور %s للوقت %s", post_id, when.isoformat())
        return post_id

    def list_scheduled(self) -> list[dict]:
        """يعيد قائمة المنشورات المجدولة غير المنشورة بعد."""
        return list(
            self.client.paginate(
                f"{self.page_id}/scheduled_posts",
                fields="id,message,scheduled_publish_time",
            )
        )

    def delete_post(self, post_id: str) -> bool:
        result = self.client.delete(post_id)
        return bool(result.get("success", False))

    @staticmethod
    def _validate_time(when: datetime) -> int:
        if when.tzinfo is None:
            when = when.astimezone()
        now = datetime.now(timezone.utc)
        delta = (when.astimezone(timezone.utc) - now).total_seconds()
        if delta < MIN_SCHEDULE_SECONDS:
            raise ValueError("وقت الجدولة يجب أن يكون بعد 10 دقائق على الأقل من الآن.")
        if delta > MAX_SCHEDULE_SECONDS:
            raise ValueError("وقت الجدولة يجب أن يكون خلال 75 يومًا من الآن.")
        return int(when.astimezone(timezone.utc).timestamp())
