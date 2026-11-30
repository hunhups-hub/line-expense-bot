from datetime import datetime

from expense_bot.service import HELP_TEXT, INVALID_TEXT, THAI_TZ


def test_record_expense(service, store):
    reply = service.handle_text("U1", "ข้าว 50")
    assert "รายจ่าย" in reply and "ข้าว" in reply and "50.00" in reply
    e = store.list_entries("U1")[0]
    assert (e.type, e.category, e.amount) == ("รายจ่าย", "ข้าว", 50.0)
    assert (e.date, e.time) == ("2026-11-30", "12:00:00")


def test_record_income(service, store):
    reply = service.handle_text("U1", "+เงินเดือน 5000")
    assert "รายรับ" in reply and "5,000.00" in reply
    assert store.list_entries("U1")[0].type == "รายรับ"


def test_summary_today_and_month(service, store, clock):
    clock.dt = datetime(2026, 11, 5, 10, 0, tzinfo=THAI_TZ)
    service.handle_text("U1", "+เงินเดือน 5000")
    clock.dt = datetime(2026, 11, 30, 10, 0, tzinfo=THAI_TZ)
    service.handle_text("U1", "ข้าว 50")
    service.handle_text("U1", "กาแฟ 70.50")
    clock.dt = datetime(2026, 10, 30, 10, 0, tzinfo=THAI_TZ)  # เดือนก่อน
    service.handle_text("U1", "ของใหญ่ 999")
    clock.dt = datetime(2026, 11, 30, 20, 0, tzinfo=THAI_TZ)
    reply = service.handle_text("U1", "สรุป")
    today, month = reply.split("\n\n")
    assert "รายรับ 0.00" in today
    assert "รายจ่าย 120.50" in today
    assert "คงเหลือ -120.50" in today
    assert "รายรับ 5,000.00" in month
    assert "รายจ่าย 120.50" in month
    assert "คงเหลือ 4,879.50" in month


def test_summary_empty(service):
    reply = service.handle_text("U1", "สรุป")
    assert reply.count("คงเหลือ 0.00") == 2


def test_summary_per_user(service):
    service.handle_text("U1", "ข้าว 50")
    service.handle_text("U2", "ข้าว 999")
    reply = service.handle_text("U1", "สรุป")
    assert "50.00" in reply and "999" not in reply


def test_delete_last(service, store):
    service.handle_text("U1", "ข้าว 50")
    service.handle_text("U1", "กาแฟ 60")
    reply = service.handle_text("U1", "ลบล่าสุด")
    assert "กาแฟ" in reply and "60.00" in reply
    assert [e.category for e in store.list_entries("U1")] == ["ข้าว"]


def test_delete_last_empty(service):
    assert service.handle_text("U1", "ลบล่าสุด") == "ไม่มีรายการให้ลบ"


def test_help(service):
    assert service.handle_text("U1", "ช่วยเหลือ") == HELP_TEXT


def test_invalid_replies_with_usage(service, store):
    for text in ["สวัสดี", "ข้าว", "ข้าว abc", "ข้าว -5", ""]:
        assert service.handle_text("U1", text) == INVALID_TEXT
    assert store.list_entries("U1") == []
    assert "ข้าว 50" in INVALID_TEXT and "+เงินเดือน 5000" in INVALID_TEXT


def test_file_locked_gives_friendly_error(service, store, monkeypatch):
    def boom(*a, **k):
        raise PermissionError
    monkeypatch.setattr(store, "add", boom)
    assert "ปิดไฟล์" in service.handle_text("U1", "ข้าว 50")


# --- รายการ / ลบ <เลข> ---

def test_list_shows_latest_first_with_numbers(service):
    service.handle_text("U1", "ข้าว 50")
    service.handle_text("U1", "+เงินเดือน 5000")
    service.handle_text("U1", "กาแฟ 60")
    reply = service.handle_text("U1", "รายการ")
    lines = reply.splitlines()
    assert lines[1].startswith("1.") and "กาแฟ" in lines[1] and "-60.00" in lines[1]
    assert lines[2].startswith("2.") and "เงินเดือน" in lines[2] and "+5,000.00" in lines[2]
    assert lines[3].startswith("3.") and "ข้าว" in lines[3]
    assert "30/11 12:00" in lines[1]


def test_list_limited_to_10(service):
    for i in range(15):
        service.handle_text("U1", f"ของ{i} {i + 1}")
    reply = service.handle_text("U1", "รายการ")
    numbered = [l for l in reply.splitlines() if l[:1].isdigit() and ". " in l]
    assert len(numbered) == 10 and numbered[-1].startswith("10. ")
    assert "ของ14" in reply and "ของ4 " not in reply


def test_list_empty_and_per_user(service):
    assert service.handle_text("U1", "รายการ") == "ยังไม่มีรายการ"
    service.handle_text("U2", "ข้าว 50")
    assert service.handle_text("U1", "รายการ") == "ยังไม่มีรายการ"


def test_delete_nth(service, store):
    for text in ["ข้าว 50", "กาแฟ 60", "ขนม 20"]:
        service.handle_text("U1", text)
    reply = service.handle_text("U1", "ลบ 2")  # กาแฟ
    assert "ลำดับที่ 2" in reply and "กาแฟ" in reply and "60.00" in reply
    assert [e.category for e in store.list_entries("U1")] == ["ข้าว", "ขนม"]


def test_delete_nth_without_space_and_only_own(service, store):
    service.handle_text("U1", "ข้าว 50")
    service.handle_text("U2", "กาแฟ 60")
    service.handle_text("U1", "ลบ1")
    assert store.list_entries("U1") == []
    assert len(store.list_entries("U2")) == 1


def test_delete_nth_out_of_range(service, store):
    service.handle_text("U1", "ข้าว 50")
    reply = service.handle_text("U1", "ลบ 5")
    assert "ไม่มีรายการลำดับที่ 5" in reply
    assert len(store.list_entries("U1")) == 1


def test_delete_zero_is_invalid(service):
    assert service.handle_text("U1", "ลบ 0") == INVALID_TEXT
