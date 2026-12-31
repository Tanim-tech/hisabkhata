import pytest

import khata


@pytest.fixture
def con():
    return khata.connect(":memory:")  # a temporary database for each test


def test_due_goes_down_after_payment(con):
    sale = khata.add_sale(con, "A", "Rice", 1000, 400)
    khata.add_payment(con, sale, 250)
    assert khata.sales(con)[0]["due"] == 350


def test_cannot_pay_more_than_due(con):
    sale = khata.add_sale(con, "A", "Rice", 100)
    with pytest.raises(ValueError):
        khata.add_payment(con, sale, 101)


@pytest.mark.parametrize("customer,total,paid", [("", 10, 0), ("A", 0, 0), ("A", 10, 11), ("A", 10, -1)])
def test_bad_sale_is_rejected(con, customer, total, paid):
    with pytest.raises(ValueError):
        khata.add_sale(con, customer, "x", total, paid)
    assert khata.sales(con) == []


def test_small_amounts_stay_exact(con):
    sale = khata.add_sale(con, "A", "x", 0.30, 0.10)
    khata.add_payment(con, sale, 0.20)
    assert khata.sales(con)[0]["due"] == 0


def test_monthly_profit(con):
    khata.add_sale(con, "A", "x", 900, day="2026-11-05")
    khata.add_expense(con, "Rent", 300, day="2026-11-20")
    assert khata.monthly(con) == [{"month": "2026-11", "sales": 900, "expenses": 300, "profit": 600}]


def test_delete_sale_removes_payments(con):
    sale = khata.add_sale(con, "A", "x", 50, 50)
    khata.delete_row(con, "sales", sale)
    assert con.execute("SELECT COUNT(*) FROM payments").fetchone()[0] == 0
