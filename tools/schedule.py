"""Posting days and times (JST). Owner decision 2026-12-05:
- carousel every 5 days from 2026-12-05 (12/10, 12/15, 12/20, 12/25, ...) at 12:00
- reel every 2 days from 2026-12-05 (12/7, 12/9, 12/11, ...) at 20:00
Usage: python3 -I tools/schedule.py <YYYY-MM-DD> carousel|reel   -> HH:MM, or "-" when that day is not a posting day
       python3 -I tools/schedule.py days <from YYYY-MM-DD> <to YYYY-MM-DD> carousel|reel -> posting days in the range
"""
import datetime as dt, sys
BASE = dt.date(2026, 12, 5)
EVERY = {"carousel": 5, "reel": 2}
TIMES = {"carousel": "12:00", "reel": "20:00"}
def is_day(kind, date): return (date - BASE).days % EVERY[kind] == 0
def slot(kind, date=None): return TIMES[kind]
def days(kind, a, b): return [a + dt.timedelta(n) for n in range((b - a).days + 1) if is_day(kind, a + dt.timedelta(n))]
if __name__ == "__main__":
    if sys.argv[1] == "days":
        a, b = dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3])
        print(" ".join(d.isoformat() for d in days(sys.argv[4], a, b)))
    else:
        d = dt.date.fromisoformat(sys.argv[1]); print(TIMES[sys.argv[2]] if is_day(sys.argv[2], d) else "-")
