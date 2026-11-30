"""บันทึก/อ่านรายการจาก Excel (openpyxl)"""
import threading
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from openpyxl import Workbook, load_workbook

TYPE_EXPENSE = "รายจ่าย"
TYPE_INCOME = "รายรับ"

HEADERS = ["วันที่", "เวลา", "user_id", "ประเภท", "หมวด", "จำนวนเงิน"]
DATE_FMT = "%Y-%m-%d"
TIME_FMT = "%H:%M:%S"


@dataclass(frozen=True)
class Entry:
    date: str  # YYYY-MM-DD
    time: str  # HH:MM:SS
    user_id: str
    type: str
    category: str
    amount: float


class ExpenseStore:
    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def add(self, user_id: str, type_: str, category: str, amount: float,
            when: datetime) -> Entry:
        entry = Entry(when.strftime(DATE_FMT), when.strftime(TIME_FMT),
                      user_id, type_, category, amount)
        with self._lock:
            wb = self._open()
            ws = wb.active
            ws.append([entry.date, entry.time, entry.user_id, entry.type,
                       entry.category, entry.amount])
            # กัน Excel formula injection: ข้อความที่ขึ้นต้นด้วย = ต้องเก็บเป็นข้อความ
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
            self._save(wb)
        return entry

    def list_entries(self, user_id: str) -> List[Entry]:
        with self._lock:
            if not self.path.exists():
                return []
            wb = load_workbook(self.path, read_only=True)
            try:
                return [e for _, e in self._rows(wb.active) if e.user_id == user_id]
            finally:
                wb.close()

    def delete_last(self, user_id: str) -> Optional[Entry]:
        """ลบรายการล่าสุดของ user นั้น คืนรายการที่ลบ (ไม่มี -> None)"""
        return self.delete_nth_latest(user_id, 1)

    def delete_nth_latest(self, user_id: str, n: int) -> Optional[Entry]:
        """ลบรายการลำดับที่ n นับจากล่าสุด (1 = ล่าสุด) ของ user นั้น
        คืนรายการที่ลบ ถ้าไม่มีลำดับนั้นคืน None"""
        if n < 1:
            return None
        with self._lock:
            if not self.path.exists():
                return None
            wb = self._open()
            ws = wb.active
            mine = [(row_idx, entry) for row_idx, entry in self._rows(ws)
                    if entry.user_id == user_id]
            if n > len(mine):
                wb.close()
                return None
            row_idx, entry = mine[-n]
            ws.delete_rows(row_idx)
            self._save(wb)
            return entry

    # --- internal ---
    def _open(self) -> Workbook:
        if self.path.exists():
            return load_workbook(self.path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        wb = Workbook()
        wb.active.title = "expenses"
        wb.active.append(HEADERS)
        return wb

    def _save(self, wb: Workbook) -> None:
        # เขียนไฟล์ชั่วคราวก่อนแล้วค่อยแทนที่ กันไฟล์พังถ้าเขียนไม่จบ
        tmp = self.path.with_name(self.path.name + ".tmp")
        wb.save(tmp)
        wb.close()
        tmp.replace(self.path)

    @staticmethod
    def _rows(ws):
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if row_idx == 1 or row is None or len(row) < 6 or row[2] is None:
                continue
            try:
                amount = float(row[5])
            except (TypeError, ValueError):
                continue
            yield row_idx, Entry(str(row[0]), str(row[1]), str(row[2]),
                                 str(row[3]), str(row[4]), amount)
