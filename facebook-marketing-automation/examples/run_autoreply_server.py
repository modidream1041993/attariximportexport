"""خادم Webhook للرد التلقائي على رسائل Messenger.

يشغّل خادم Flask يستقبل رسائل Messenger من فيسبوك ويرد عليها حسب القواعد.
إعداد الـ Webhook: من إعدادات تطبيقك على فيسبوك أضف رابط هذا الخادم
(مثلًا عبر ngrok) وضع نفس FB_VERIFY_TOKEN الموجود في .env.

الاستخدام:
    python -m examples.run_autoreply_server
"""

import hashlib
import hmac
import json
import logging

from flask import Flask, request

from . import _bootstrap  # noqa: F401
from fbmarketing.client import FacebookClient
from fbmarketing.auto_reply import DEFAULT_RULES, build_messenger_reply, send_messenger_message

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger("fbmarketing")

app = Flask(__name__)
client = FacebookClient()
RULES = DEFAULT_RULES


@app.get("/webhook")
def verify():
    """التحقق من الـ Webhook عند الإعداد."""
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == client.settings.verify_token:
        return challenge or "", 200
    return "forbidden", 403


def _valid_signature(payload: bytes) -> bool:
    secret = client.settings.app_secret
    if not secret:
        return True  # التحقق من التوقيع اختياري في التطوير
    signature = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, expected)


@app.post("/webhook")
def receive():
    if not _valid_signature(request.get_data()):
        return "invalid signature", 403

    body = request.get_json(force=True, silent=True) or {}
    for entry in body.get("entry", []):
        for event in entry.get("messaging", []):
            sender = event.get("sender", {}).get("id")
            text = event.get("message", {}).get("text")
            if sender and text:
                reply = build_messenger_reply(RULES, text)
                logger.info("رسالة من %s: %s -> رد: %s", sender, text, reply)
                try:
                    send_messenger_message(client, sender, reply)
                except Exception as exc:  # noqa: BLE001
                    logger.error("تعذّر إرسال الرد: %s", exc)
    return "ok", 200


if __name__ == "__main__":
    print("🚀 خادم الرد التلقائي يعمل على المنفذ 5000")
    app.run(host="0.0.0.0", port=5000)
