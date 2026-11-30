"""logic หลักของบอท: ข้อความเข้า -> ข้อความตอบ (ไม่พึ่ง LINE จึงเทสต์ง่าย)"""
from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

from . import parser
from .storage import TYPE_EXPENSE, TYPE_INCOME, ExpenseStore

THAI_TZ = timezone(timedelta(hours=7))

HELP_TEXT = (
    "วิธีใช้บอทจดรายรับรายจ่าย\n"
    "\n"
    "• รายจ่าย: พิมพ์ หมวด แล้วเว้นวรรคตามด้วยจำนวนเงิน\n"
    "  เช่น  ข้าว 50\n"
    "• รายรับ: ใส่ + หน้าหมวด\n"
    "  เช่น  +เงินเดือน 5000\n"
    "• สรุป — ดูยอดรับ/จ่าย/คงเหลือ ของวันนี้และเดือนนี้\n"
    "• รายการ — ดู 10 รายการล่าสุดพร้อมเลขลำดับ\n"
    "• ลบ 3 — ลบรายการลำดับที่ 3 (ดูเลขจากคำสั่ง รายการ)\n"
    "• ลบล่าสุด — ลบรายการล่าสุดของคุณ\n"
    "• ช่วยเหลือ — แสดงข้อความนี้"
)

INVALID_TEXT = (
    "พิมพ์รูปแบบไม่ถูกต้อง\n"
    "ลองพิมพ์แบบนี้:\n"
    "• รายจ่าย: ข้าว 50\n"
    "• รายรับ: +เงินเดือน 5000\n"
    "• คำสั่ง: สรุป / รายการ / ลบ 3 / ลบล่าสุด / ช่วยเหลือ\n"
    "(จำนวนเงินต้องเป็นตัวเลขมากกว่า 0 และเว้นวรรคหลังหมวด)"
)

SAVE_ERROR_TEXT = (
    "บันทึกไม่สำเร็จ ไฟล์ Excel อาจถูกเปิดค้างอยู่ "
    "กรุณาปิดไฟล์แล้วลองใหม่อีกครั้ง"
)


LIST_SIZE = 10


def fmt_money(value: float) -> str:
    return f"{value:,.2f}"


class ExpenseService:
    def __init__(self, store: ExpenseStore,
                 now: Optional[Callable[[], datetime]] = None):
        self.store = store
        self._now = now or (lambda: datetime.now(THAI_TZ))

    def handle_text(self, user_id: str, text: str) -> str:
        cmd = parser.parse_message(text)
        try:
            if cmd.kind in (parser.EXPENSE, parser.INCOME):
                return self._record(user_id, cmd)
            if cmd.kind == parser.SUMMARY:
                return self._summary(user_id)
            if cmd.kind == parser.DELETE_LAST:
                return self._delete_last(user_id)
            if cmd.kind == parser.DELETE_NTH:
                return self._delete_nth(user_id, cmd.index)
            if cmd.kind == parser.LIST:
                return self._list(user_id)
            if cmd.kind == parser.HELP:
                return HELP_TEXT
        except PermissionError:
            return SAVE_ERROR_TEXT
        return INVALID_TEXT

    def _record(self, user_id, cmd) -> str:
        type_ = TYPE_INCOME if cmd.kind == parser.INCOME else TYPE_EXPENSE
        entry = self.store.add(user_id, type_, cmd.category, cmd.amount,
                               self._now())
        return f"บันทึก{type_}แล้ว: {entry.category} {fmt_money(entry.amount)} บาท"

    def _delete_last(self, user_id) -> str:
        entry = self.store.delete_last(user_id)
        if entry is None:
            return "ไม่มีรายการให้ลบ"
        return (f"ลบรายการล่าสุดแล้ว: {entry.type} {entry.category} "
                f"{fmt_money(entry.amount)} บาท")

    def _delete_nth(self, user_id, n) -> str:
        entry = self.store.delete_nth_latest(user_id, n)
        if entry is None:
            return (f"ไม่มีรายการลำดับที่ {n}\n"
                    "พิมพ์ รายการ เพื่อดูเลขลำดับก่อน")
        return (f"ลบรายการลำดับที่ {n} แล้ว: {entry.type} {entry.category} "
                f"{fmt_money(entry.amount)} บาท ({self._short_date(entry)})")

    def _list(self, user_id) -> str:
        entries = self.store.list_entries(user_id)
        if not entries:
            return "ยังไม่มีรายการ"
        latest = list(reversed(entries))[:LIST_SIZE]
        lines = [f"{len(latest)} รายการล่าสุด (1 = ล่าสุด)"]
        for i, e in enumerate(latest, start=1):
            sign = "+" if e.type == TYPE_INCOME else "-"
            lines.append(f"{i}. {self._short_date(e)} {e.category} "
                         f"{sign}{fmt_money(e.amount)}")
        lines.append("\nพิมพ์ ลบ <เลข> เพื่อลบ เช่น ลบ 2")
        return "\n".join(lines)

    @staticmethod
    def _short_date(e) -> str:
        # "2026-11-30" + "18:52:10" -> "30/11 18:52"
        try:
            _, m, d = e.date.split("-")
            return f"{d}/{m} {e.time[:5]}"
        except ValueError:
            return f"{e.date} {e.time}"

    def _summary(self, user_id) -> str:
        now = self._now()
        today = now.strftime("%Y-%m-%d")
        month = now.strftime("%Y-%m")
        entries = self.store.list_entries(user_id)
        day = self._totals(e for e in entries if e.date == today)
        mon = self._totals(e for e in entries if e.date.startswith(month))
        return (f"สรุปวันนี้ ({today})\n{self._block(day)}\n\n"
                f"สรุปเดือนนี้ ({month})\n{self._block(mon)}")

    @staticmethod
    def _totals(entries):
        income = expense = 0.0
        for e in entries:
            if e.type == TYPE_INCOME:
                income += e.amount
            elif e.type == TYPE_EXPENSE:
                expense += e.amount
        return round(income, 2), round(expense, 2)

    @staticmethod
    def _block(totals) -> str:
        income, expense = totals
        return (f"รายรับ {fmt_money(income)} บาท\n"
                f"รายจ่าย {fmt_money(expense)} บาท\n"
                f"คงเหลือ {fmt_money(round(income - expense, 2))} บาท")
