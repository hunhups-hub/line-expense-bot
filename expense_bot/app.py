"""ส่วน LINE: Flask webhook + ตรวจ signature"""
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, request
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (ApiClient, Configuration, MessagingApi,
                                  ReplyMessageRequest, TextMessage)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from .service import ExpenseService
from .storage import ExpenseStore

ROOT = Path(__file__).resolve().parent.parent
log = logging.getLogger(__name__)


def create_app(channel_secret: str, access_token: str, expenses_file,
               reply_func=None) -> Flask:
    """reply_func(reply_token, text) ใส่เองได้เพื่อใช้ในเทสต์"""
    app = Flask(__name__)
    handler = WebhookHandler(channel_secret)
    service = ExpenseService(ExpenseStore(expenses_file))
    configuration = Configuration(access_token=access_token)

    def reply(reply_token: str, text: str) -> None:
        if reply_func is not None:
            reply_func(reply_token, text)
            return
        with ApiClient(configuration) as client:
            MessagingApi(client).reply_message(ReplyMessageRequest(
                reply_token=reply_token, messages=[TextMessage(text=text)]))

    @app.get("/")
    def health():
        return "ok"

    @app.post("/callback")
    def callback():
        signature = request.headers.get("X-Line-Signature", "")
        body = request.get_data(as_text=True)
        try:
            handler.handle(body, signature)
        except InvalidSignatureError:
            abort(400)
        return "OK"

    @handler.add(MessageEvent, message=TextMessageContent)
    def on_text(event):
        user_id = getattr(event.source, "user_id", None)
        if not user_id:
            return
        text = service.handle_text(user_id, event.message.text)
        try:
            reply(event.reply_token, text)
        except Exception:
            log.exception("ตอบกลับ LINE ไม่สำเร็จ")

    return app


def main() -> None:
    load_dotenv(ROOT / ".env")
    secret = os.getenv("LINE_CHANNEL_SECRET", "").strip()
    token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
    if not secret or not token:
        raise SystemExit(
            "ไม่พบ LINE_CHANNEL_SECRET / LINE_CHANNEL_ACCESS_TOKEN\n"
            "คัดลอก .env.example เป็น .env แล้วใส่ค่าจริงก่อน (ดู docs/USER_GUIDE.md)")
    path = Path(os.getenv("EXPENSES_FILE", "data/expenses.xlsx"))
    if not path.is_absolute():
        path = ROOT / path
    app = create_app(secret, token, path)
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
