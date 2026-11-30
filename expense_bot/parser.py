"""แปลงข้อความจากผู้ใช้เป็นคำสั่ง (ไม่ยุ่งกับ LINE หรือไฟล์)"""
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Optional

EXPENSE = "expense"
INCOME = "income"
SUMMARY = "summary"
DELETE_LAST = "delete_last"
DELETE_NTH = "delete_nth"
LIST = "list"
HELP = "help"
INVALID = "invalid"

MAX_AMOUNT = Decimal("999999999.99")
MAX_CATEGORY_LEN = 50

_DELETE_NTH_RE = re.compile(r"^ลบ\s*(\d{1,3})$")
_AMOUNT_RE = re.compile(r"^(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?$")

_COMMANDS = {
    "สรุป": SUMMARY,
    "ลบล่าสุด": DELETE_LAST,
    "รายการ": LIST,
    "ช่วยเหลือ": HELP,
}


@dataclass(frozen=True)
class Command:
    kind: str
    category: Optional[str] = None
    amount: Optional[float] = None
    index: Optional[int] = None  # สำหรับ "ลบ <เลข>" (1 = ล่าสุด)


INVALID_COMMAND = Command(INVALID)


def parse_message(text: str) -> Command:
    """ข้อความ -> Command; รูปแบบผิดคืน Command(kind=INVALID)"""
    text = " ".join((text or "").split())
    if not text:
        return INVALID_COMMAND

    if text in _COMMANDS:
        return Command(_COMMANDS[text])

    m = _DELETE_NTH_RE.match(text)
    if m:
        n = int(m.group(1))
        return Command(DELETE_NTH, index=n) if n >= 1 else INVALID_COMMAND

    kind = EXPENSE
    if text.startswith("+"):
        kind = INCOME
        text = text[1:].lstrip()

    category, sep, amount_text = text.rpartition(" ")
    if not sep or not category:
        return INVALID_COMMAND
    if len(category) > MAX_CATEGORY_LEN:
        return INVALID_COMMAND

    amount = _parse_amount(amount_text)
    if amount is None:
        return INVALID_COMMAND
    return Command(kind, category, amount)


def _parse_amount(text: str) -> Optional[float]:
    if not _AMOUNT_RE.match(text):
        return None
    try:
        value = Decimal(text.replace(",", ""))
    except InvalidOperation:
        return None
    if value <= 0 or value > MAX_AMOUNT:
        return None
    return float(value)
