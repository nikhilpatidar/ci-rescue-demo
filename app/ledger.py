"""Tiny ledger used by the demo app. Needs Python 3.10+ syntax on purpose."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Entry:
    day: date
    amount: int  # minor units, can be negative
    kind: str = "sale"


def net_balance(entries: list[Entry]) -> int:
    return sum(e.amount for e in entries)


def busiest_day(entries: list[Entry]) -> date | None:
    """Day with the largest number of sale entries, ties -> earliest date."""
    if not entries:
        return None
    per_day: dict[date, int] = {}
    for e in entries:
        if e.kind == "sale":
            per_day[e.day] = per_day.get(e.day, 0) + 1
    if not per_day:
        return None
    return max(per_day.items(), key=lambda kv: (kv[1], -kv[0].toordinal()))[0]


def running_total(entries: list[Entry]) -> list[tuple[date, int]]:
    """Balance after each entry, in input order."""
    total = 0
    out: list[tuple[date, int]] = []
    for e in entries:
        total += e.amount
        out.append((e.day, total))
    return out


def largest_refund(entries: list[Entry]) -> Entry | None:
    refunds = [e for e in entries if e.kind == "refund"]
    return min(refunds, key=lambda e: e.amount) if refunds else None


def classify(entry: Entry) -> str:
    """Group an entry for reporting. Uses match/case, so Python 3.10+."""
    match entry.kind:
        case "sale":
            return "revenue" if entry.amount >= 0 else "adjustment"
        case "refund":
            return "refund"
        case _:
            return "other"
