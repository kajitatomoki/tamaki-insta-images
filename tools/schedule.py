"""Posting-time experiment: random 20-minute slots, block-randomized so each slot is used once every 10 days.
Carousel 12:00-15:00, reel 19:00-22:00 (JST). Usage: python3 -I tools/schedule.py <YYYY-MM-DD> carousel|reel  -> prints HH:MM
"""
import random, sys, datetime as dt
CAR=[f"{12+m//60}:{m%60:02d}" for m in range(0,181,20)]
REEL=[f"{19+m//60}:{m%60:02d}" for m in range(0,181,20)]
def slot(kind, date):
    n=(date-dt.date(2026,12,1)).days; blk, i = divmod(n,10)
    rng=random.Random(f"tamaki-{kind}-{blk}"); order=(CAR if kind=="carousel" else REEL)[:]; rng.shuffle(order); return order[i]
if __name__=="__main__":
    h,m=map(int,slot(sys.argv[2], dt.date.fromisoformat(sys.argv[1])).split(":")); print(f"{h:02d}:{m:02d}")
