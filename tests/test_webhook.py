import base64
import hashlib
import hmac
import json

import pytest

from expense_bot.app import create_app

SECRET = "testsecret"


def sign(body: bytes) -> str:
    return base64.b64encode(hmac.new(SECRET.encode(), body, hashlib.sha256).digest()).decode()


def payload(text="ข้าว 50", user_id="Uabc"):
    return json.dumps({
        "destination": "Uxxx",
        "events": [{
            "type": "message", "mode": "active", "timestamp": 1700000000000,
            "source": {"type": "user", "userId": user_id},
            "webhookEventId": "01", "deliveryContext": {"isRedelivery": False},
            "replyToken": "tok123",
            "message": {"type": "text", "id": "1", "quoteToken": "q", "text": text},
        }],
    }, ensure_ascii=False).encode("utf-8")


@pytest.fixture
def env(tmp_path):
    replies = []
    path = tmp_path / "x.xlsx"
    app = create_app(SECRET, "token", path,
                     reply_func=lambda t, m: replies.append((t, m)))
    return app.test_client(), replies, path


def test_bad_signature_rejected(env):
    client, replies, path = env
    r = client.post("/callback", data=payload(), headers={"X-Line-Signature": "bad"})
    assert r.status_code == 400
    assert replies == [] and not path.exists()


def test_missing_signature_rejected(env):
    client, replies, _ = env
    assert client.post("/callback", data=payload()).status_code == 400
    assert replies == []


def test_valid_signature_records_and_replies(env):
    client, replies, path = env
    body = payload()
    r = client.post("/callback", data=body, headers={"X-Line-Signature": sign(body)})
    assert r.status_code == 200
    assert replies[0][0] == "tok123"
    assert "บันทึกรายจ่ายแล้ว" in replies[0][1]
    assert path.exists()


def test_invalid_text_gets_usage_reply(env):
    client, replies, _ = env
    body = payload("พิมพ์มั่ว")
    client.post("/callback", data=body, headers={"X-Line-Signature": sign(body)})
    assert "พิมพ์รูปแบบไม่ถูกต้อง" in replies[0][1]


def test_reply_failure_does_not_500(tmp_path):
    def boom(t, m):
        raise RuntimeError("line down")
    app = create_app(SECRET, "token", tmp_path / "x.xlsx", reply_func=boom)
    body = payload()
    r = app.test_client().post("/callback", data=body,
                               headers={"X-Line-Signature": sign(body)})
    assert r.status_code == 200
