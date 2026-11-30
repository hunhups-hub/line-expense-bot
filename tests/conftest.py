from datetime import datetime

import pytest

from expense_bot.service import THAI_TZ, ExpenseService
from expense_bot.storage import ExpenseStore


class Clock:
    def __init__(self, dt):
        self.dt = dt

    def __call__(self):
        return self.dt


@pytest.fixture
def clock():
    return Clock(datetime(2026, 11, 30, 12, 0, 0, tzinfo=THAI_TZ))


@pytest.fixture
def store(tmp_path):
    return ExpenseStore(tmp_path / "data" / "expenses.xlsx")


@pytest.fixture
def service(store, clock):
    return ExpenseService(store, now=clock)
