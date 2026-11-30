import pytest

from expense_bot.parser import (DELETE_LAST, EXPENSE, HELP, INCOME, INVALID,
                                SUMMARY, parse_message)


def test_expense():
    c = parse_message("ข้าว 50")
    assert (c.kind, c.category, c.amount) == (EXPENSE, "ข้าว", 50.0)


def test_income():
    c = parse_message("+เงินเดือน 5000")
    assert (c.kind, c.category, c.amount) == (INCOME, "เงินเดือน", 5000.0)


def test_income_space_after_plus():
    assert parse_message("+ ขายของ 120").category == "ขายของ"


def test_decimal_and_thousands_separator():
    assert parse_message("ทีวี 12,500.50").amount == 12500.50
    assert parse_message("กาแฟ 45.5").amount == 45.5


def test_multiword_category():
    c = parse_message("กาแฟ ร้านหน้าปากซอย 60")
    assert c.category == "กาแฟ ร้านหน้าปากซอย"
    assert c.amount == 60.0


def test_extra_whitespace():
    c = parse_message("  ข้าว    50  ")
    assert (c.category, c.amount) == ("ข้าว", 50.0)


@pytest.mark.parametrize("text,kind", [
    ("สรุป", SUMMARY), ("ลบล่าสุด", DELETE_LAST), ("ช่วยเหลือ", HELP),
    ("  สรุป ", SUMMARY),
])
def test_commands(text, kind):
    assert parse_message(text).kind == kind


@pytest.mark.parametrize("text", [
    "", "   ", None, "ข้าว", "50", "ข้าว ห้าสิบ", "ข้าว50", "ข้าว 0",
    "ข้าว -50", "ข้าว 1e5", "ข้าว nan", "ข้าว inf", "ข้าว 5.555",
    "+", "+เงินเดือน", "+ 5000", "สวัสดี", "ข้าว 1,00",
    "ข้าว 9999999999",
    "ก" * 51 + " 10",
])
def test_invalid(text):
    assert parse_message(text).kind == INVALID
