"""عميل أساسي للتعامل مع Facebook Graph API.

يغلّف طلبات HTTP ويتعامل مع الأخطاء وحدود المعدّل (Rate Limiting) بشكل موحّد،
حتى تبني عليه بقية الوحدات (النشر، التحليلات، الإعلانات...).
"""

from __future__ import annotations

import logging
import time
from typing import Any

import requests

from .config import Settings

logger = logging.getLogger("fbmarketing")

GRAPH_BASE = "https://graph.facebook.com"


class FacebookAPIError(RuntimeError):
    """خطأ راجع من Graph API."""

    def __init__(self, message: str, *, code: int | None = None, subcode: int | None = None):
        super().__init__(message)
        self.code = code
        self.subcode = subcode


class FacebookClient:
    """غلاف بسيط حول Graph API مع إعادة المحاولة عند حدود المعدّل."""

    def __init__(self, settings: Settings | None = None, *, max_retries: int = 3):
        self.settings = settings or Settings.from_env()
        self.max_retries = max_retries
        self._session = requests.Session()

    @property
    def base_url(self) -> str:
        return f"{GRAPH_BASE}/{self.settings.api_version}"

    # ----- طلبات منخفضة المستوى ------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        params = dict(params or {})
        params.setdefault("access_token", self.settings.page_access_token)

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self._session.request(
                    method, url, params=params, data=data, files=files, timeout=30
                )
            except requests.RequestException as exc:  # مشاكل شبكة
                last_error = exc
                wait = 2 ** attempt
                logger.warning("خطأ شبكة (محاولة %s): %s — إعادة بعد %ss", attempt, exc, wait)
                time.sleep(wait)
                continue

            payload = self._safe_json(resp)

            if resp.status_code == 200:
                return payload

            error = payload.get("error", {})
            code = error.get("code")
            subcode = error.get("error_subcode")
            message = error.get("message", resp.text)

            # 4 = User request limit reached, 17 = user rate limit, 613 = calls too many
            if code in (4, 17, 32, 613) and attempt < self.max_retries:
                wait = 2 ** attempt * 5
                logger.warning("تجاوز حد المعدّل — انتظار %ss ثم إعادة المحاولة", wait)
                time.sleep(wait)
                continue

            raise FacebookAPIError(message, code=code, subcode=subcode)

        raise FacebookAPIError(f"فشل الطلب بعد {self.max_retries} محاولات: {last_error}")

    @staticmethod
    def _safe_json(resp: requests.Response) -> dict[str, Any]:
        try:
            return resp.json()
        except ValueError:
            return {"error": {"message": resp.text or "استجابة غير صالحة"}}

    # ----- أفعال عامة ----------------------------------------------------------

    def get(self, path: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", path, params=params)

    def post(self, path: str, *, data: dict[str, Any] | None = None,
             files: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._request("POST", path, data=data, files=files)

    def delete(self, path: str, **params: Any) -> dict[str, Any]:
        return self._request("DELETE", path, params=params)

    # ----- أدوات مساعدة --------------------------------------------------------

    def whoami(self) -> dict[str, Any]:
        """يتحقق من صحة التوكن ويعيد بيانات الصفحة."""
        return self.get(self.settings.page_id, fields="id,name,category,fan_count")

    def paginate(self, path: str, **params: Any):
        """مولّد يمرّ على كل الصفحات في نتائج Graph API تلقائيًا."""
        result = self.get(path, **params)
        while True:
            for item in result.get("data", []):
                yield item
            next_url = result.get("paging", {}).get("next")
            if not next_url:
                break
            resp = self._session.get(next_url, timeout=30)
            result = self._safe_json(resp)
            if "error" in result:
                raise FacebookAPIError(result["error"].get("message", "خطأ في التصفّح"))
