from datetime import date

import pytest

from app.ledger import Entry, busiest_day, classify, largest_refund, net_balance, running_total


def d(day: int) -> date:
    return date(2026, 1, day)


def test_net_balance_sums_all_kinds():
    entries = [Entry(d(1), 500), Entry(d(1), -200, "refund"), Entry(d(2), 300)]
    assert net_balance(entries) == 600


def test_busiest_day_ignores_refunds():
    entries = [
        Entry(d(1), 100), Entry(d(1), -50, "refund"), Entry(d(1), 100),
        Entry(d(2), 100),
    ]
    assert busiest_day(entries) == d(1)


def test_busiest_day_ties_go_to_earliest():
    entries = [Entry(d(3), 100), Entry(d(1), 100), Entry(d(2), 50)]
    assert busiest_day(entries) == d(1)


def test_busiest_day_with_no_sales_is_none():
    assert busiest_day([Entry(d(1), -100, "refund")]) is None
    assert busiest_day([]) is None


def test_running_total_resets_nothing():
    entries = [Entry(d(1), 100), Entry(d(1), -30, "refund"), Entry(d(2), 10)]
    assert running_total(entries) == [(d(1), 100), (d(1), 70), (d(2), 80)]


def test_largest_refund_is_most_negative():
    entries = [Entry(d(1), -10, "refund"), Entry(d(2), -90, "refund"), Entry(d(3), -30, "refund")]
    refund = largest_refund(entries)
    assert refund is not None and refund.amount == -90


def test_largest_refund_none_when_no_refunds():
    assert largest_refund([Entry(d(1), 10)]) is None


def test_classify_groups_kinds():
    assert classify(Entry(d(1), 100)) == "revenue"
    assert classify(Entry(d(1), -100)) == "adjustment"
    assert classify(Entry(d(1), -100, "refund")) == "refund"
    assert classify(Entry(d(1), 0, "note")) == "other"
