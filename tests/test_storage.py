from datetime import datetime

from openpyxl import load_workbook

from expense_bot.storage import HEADERS, TYPE_EXPENSE, TYPE_INCOME

NOW = datetime(2026, 11, 30, 9, 5, 7)


def test_creates_file_with_headers_and_row(store):
    store.add("U1", TYPE_EXPENSE, "ข้าว", 50.0, NOW)
    ws = load_workbook(store.path).active
    rows = list(ws.iter_rows(values_only=True))
    assert list(rows[0]) == HEADERS
    assert list(rows[1]) == ["2026-11-30", "09:05:07", "U1", "รายจ่าย", "ข้าว", 50.0]


def test_appends_multiple(store):
    store.add("U1", TYPE_EXPENSE, "ข้าว", 50.0, NOW)
    store.add("U1", TYPE_INCOME, "เงินเดือน", 5000.0, NOW)
    assert len(store.list_entries("U1")) == 2


def test_users_isolated(store):
    store.add("U1", TYPE_EXPENSE, "ข้าว", 50.0, NOW)
    store.add("U2", TYPE_EXPENSE, "กาแฟ", 60.0, NOW)
    assert [e.category for e in store.list_entries("U1")] == ["ข้าว"]
    assert [e.category for e in store.list_entries("U2")] == ["กาแฟ"]


def test_list_when_no_file(store):
    assert store.list_entries("U1") == []


def test_delete_last_only_own_and_latest(store):
    store.add("U1", TYPE_EXPENSE, "a", 1.0, NOW)
    store.add("U2", TYPE_EXPENSE, "b", 2.0, NOW)
    store.add("U1", TYPE_EXPENSE, "c", 3.0, NOW)
    store.add("U2", TYPE_EXPENSE, "d", 4.0, NOW)
    deleted = store.delete_last("U1")
    assert deleted.category == "c"
    assert [e.category for e in store.list_entries("U1")] == ["a"]
    assert [e.category for e in store.list_entries("U2")] == ["b", "d"]


def test_delete_last_nothing(store):
    assert store.delete_last("U1") is None
    store.add("U2", TYPE_EXPENSE, "b", 2.0, NOW)
    assert store.delete_last("U1") is None
    assert len(store.list_entries("U2")) == 1


def test_formula_text_stored_as_text(store):
    store.add("U1", TYPE_EXPENSE, "=1+1", 10.0, NOW)
    ws = load_workbook(store.path).active
    cell = ws.cell(row=2, column=5)
    assert cell.data_type == "s"
    assert cell.value == "=1+1"
    assert store.list_entries("U1")[0].category == "=1+1"


def test_delete_nth_latest(store):
    for c in "abcd":
        store.add("U1", TYPE_EXPENSE, c, 1.0, NOW)
    store.add("U2", TYPE_EXPENSE, "x", 1.0, NOW)
    assert store.delete_nth_latest("U1", 3).category == "b"
    assert [e.category for e in store.list_entries("U1")] == ["a", "c", "d"]
    assert store.delete_nth_latest("U1", 4) is None
    assert store.delete_nth_latest("U1", 0) is None
    assert [e.category for e in store.list_entries("U2")] == ["x"]
