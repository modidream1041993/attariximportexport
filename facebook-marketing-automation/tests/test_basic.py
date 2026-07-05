"""اختبارات وحدة أساسية لا تحتاج اتصالًا فعليًا بفيسبوك."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fbmarketing.config import Settings
from fbmarketing.auto_reply import KeywordRule, build_messenger_reply
from fbmarketing.scheduler import PostScheduler


def _dummy_settings() -> Settings:
    return Settings(page_access_token="TEST", page_id="123", api_version="v19.0")


def test_settings_missing_raises(monkeypatch):
    monkeypatch.delenv("FB_PAGE_ACCESS_TOKEN", raising=False)
    monkeypatch.delenv("FB_PAGE_ID", raising=False)
    with pytest.raises(RuntimeError):
        Settings.from_env()


def test_keyword_rule_matches():
    rule = KeywordRule(["سعر", "price"], "الرد")
    assert rule.matches("كام السعر؟")
    assert rule.matches("what is the PRICE")
    assert not rule.matches("مرحبا")


def test_build_messenger_reply_fallback():
    rules = [KeywordRule(["توصيل"], "نعم نوصّل")]
    assert build_messenger_reply(rules, "هل يوجد توصيل؟") == "نعم نوصّل"
    assert build_messenger_reply(rules, "سؤال آخر", fallback="مرحبا") == "مرحبا"


def test_schedule_time_validation():
    # نبني الكائن دون استدعاء الشبكة عبر تمرير عميل وهمي
    class _FakeClient:
        settings = _dummy_settings()

    scheduler = PostScheduler.__new__(PostScheduler)
    scheduler.client = _FakeClient()
    scheduler.page_id = "123"

    too_soon = datetime.now().astimezone() + timedelta(minutes=2)
    with pytest.raises(ValueError):
        scheduler.schedule_post("hi", too_soon)

    too_far = datetime.now().astimezone() + timedelta(days=100)
    with pytest.raises(ValueError):
        scheduler.schedule_post("hi", too_far)
