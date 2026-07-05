"""الرد التلقائي على التعليقات ورسائل Messenger.

- `CommentResponder`: يفحص التعليقات الجديدة على المنشورات ويرد حسب كلمات مفتاحية.
- `build_messenger_reply`: يبني ردًا لرسالة Messenger واردة عبر Webhook.

الردود التلقائية مسموحة داخل سياسات Meta طالما كانت على صفحتك وتحترم نافذة
الرسائل (24 ساعة) ولا ترسل رسائل جماعية غير مرغوبة.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from .client import FacebookClient

logger = logging.getLogger("fbmarketing")


@dataclass
class KeywordRule:
    """قاعدة رد: إذا احتوى النص على أي كلمة، يُرسل الرد."""

    keywords: list[str]
    reply: str

    def matches(self, text: str) -> bool:
        low = text.lower()
        return any(kw.lower() in low for kw in self.keywords)


class CommentResponder:
    def __init__(self, rules: list[KeywordRule], client: FacebookClient | None = None):
        self.rules = rules
        self.client = client or FacebookClient()
        self._replied: set[str] = set()

    def reply_to_comment(self, comment_id: str, message: str) -> str:
        result = self.client.post(f"{comment_id}/comments", data={"message": message})
        return result.get("id", "")

    def process_post(self, post_id: str, *, private_hidden: bool = False) -> int:
        """يمرّ على تعليقات منشور ويرد على المطابق منها. يعيد عدد الردود."""
        replied_count = 0
        for comment in self.client.paginate(
            f"{post_id}/comments", fields="id,message,from", limit=50
        ):
            cid = comment.get("id")
            if not cid or cid in self._replied:
                continue
            text = comment.get("message", "") or ""
            for rule in self.rules:
                if rule.matches(text):
                    self.reply_to_comment(cid, rule.reply)
                    self._replied.add(cid)
                    replied_count += 1
                    logger.info("رد على التعليق %s", cid)
                    break
        return replied_count


def build_messenger_reply(rules: list[KeywordRule], incoming_text: str,
                          fallback: str = "شكرًا لتواصلك! سيتم الرد عليك قريبًا.") -> str:
    """يحدد الرد المناسب لرسالة Messenger واردة."""
    for rule in rules:
        if rule.matches(incoming_text):
            return rule.reply
    return fallback


def send_messenger_message(client: FacebookClient, recipient_id: str, text: str) -> dict:
    """يرسل رسالة Messenger عبر Send API (ضمن نافذة 24 ساعة)."""
    return client.post(
        "me/messages",
        data={
            "recipient": f'{{"id":"{recipient_id}"}}',
            "message": f'{{"text":{text!r}}}',
            "messaging_type": "RESPONSE",
        },
    )


# قواعد جاهزة كمثال — عدّلها حسب نشاطك
DEFAULT_RULES = [
    KeywordRule(["سعر", "بكام", "التكلفة", "price"],
                "أهلًا! يمكنك معرفة الأسعار والتفاصيل من هنا 👉 (ضع رابطك)"),
    KeywordRule(["توصيل", "شحن", "delivery"],
                "نعم نوفّر خدمة التوصيل لجميع المناطق 🚚"),
    KeywordRule(["متاح", "متوفر", "available"],
                "المنتج متوفر حاليًا ✅ اطلب الآن قبل نفاد الكمية."),
]
