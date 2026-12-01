"""Posting times (JST): carousel 12:00, reel 20:00 every day (owner decision 2026-12-01; the random-slot experiment was dropped).
Usage: python3 -I tools/schedule.py <YYYY-MM-DD> carousel|reel  -> prints HH:MM
"""
import sys
TIMES={"carousel":"12:00","reel":"20:00"}
def slot(kind, date=None): return TIMES[kind]
if __name__=="__main__": print(slot(sys.argv[2]))
