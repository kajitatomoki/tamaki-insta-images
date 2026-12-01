"""Seasonal calendar for つぶあん: 24 solar terms (二十四節気) + Japanese seasonal events.

Usage: python3 -I tsubuan/tools/season.py 2026-12-15   -> prints the season info for that date as JSON
"""
import datetime as dt, json, sys

# (month, day, name, reading, imagery, palette [bg-top, bg-bottom, accent], motif)
SEKKI = [
    (1, 5, "小寒", "しょうかん", "凍てつく朝、白い息、澄んだ空", ["#1d2b4a", "#6c7fa8", "#f3f6fb"], "snow"),
    (1, 20, "大寒", "だいかん", "いちばん寒い夜、こたつ、湯気、春を待つ心", ["#18233d", "#4f5f86", "#ffe9c7"], "snow"),
    (2, 4, "立春", "りっしゅん", "梅のつぼみ、ひだまり、春の兆し", ["#f6dfe6", "#b9cfa6", "#c2456b"], "plum"),
    (2, 19, "雨水", "うすい", "雪が雨に変わる、雪どけ水、やわらかな光", ["#cfdde6", "#8fb1c4", "#ffffff"], "rain"),
    (3, 5, "啓蟄", "けいちつ", "目覚める大地、若草、ぽかぽか陽気", ["#e8f0d0", "#9cc58a", "#f4b4c4"], "petal"),
    (3, 20, "春分", "しゅんぶん", "桜の開花、旅立ち、出会いと別れ", ["#fbe3ea", "#f2b5c7", "#ffffff"], "petal"),
    (4, 4, "清明", "せいめい", "花吹雪、澄んだ青空、新しい季節", ["#dff0fb", "#f7c9d6", "#ffffff"], "petal"),
    (4, 20, "穀雨", "こくう", "春の雨、新緑、やさしい匂い", ["#d9ead3", "#7fb27f", "#ffffff"], "rain"),
    (5, 5, "立夏", "りっか", "風薫る、こいのぼり、まぶしい緑", ["#cfeeea", "#5fb59f", "#ffef9e"], "leaf"),
    (5, 21, "小満", "しょうまん", "満ちていく緑、麦の穂、夕暮れの風", ["#eaf3c8", "#a6c46a", "#ffffff"], "leaf"),
    (6, 5, "芒種", "ぼうしゅ", "紫陽花、雨の匂い、ほたる", ["#c9d3ec", "#7b86c2", "#e7d3ff"], "rain"),
    (6, 21, "夏至", "げし", "いちばん長い昼、夕焼け、夏の入口", ["#ffd9a8", "#f08a5d", "#fff6d5"], "sun"),
    (7, 7, "小暑", "しょうしょ", "七夕、天の川、短冊の願い", ["#111a3d", "#3a3f8f", "#fff4b0"], "star"),
    (7, 22, "大暑", "たいしょ", "蝉しぐれ、かき氷、花火", ["#102a54", "#2f6db5", "#ffd45c"], "firework"),
    (8, 7, "立秋", "りっしゅう", "残暑、夕立、夏の終わりの切なさ", ["#ffcf9e", "#c8668a", "#fff3e0"], "firefly"),
    (8, 23, "処暑", "しょしょ", "ひぐらし、夜風、ほどける暑さ", ["#2b2e5c", "#c07a8e", "#ffe3b3"], "firefly"),
    (9, 7, "白露", "はくろ", "朝露、すすき、虫の声", ["#e9e4d4", "#b5a77a", "#ffffff"], "dew"),
    (9, 22, "秋分", "しゅうぶん", "お月見、秋の夜長、彼岸花", ["#1e2042", "#4b3f72", "#ffe08a"], "moon"),
    (10, 8, "寒露", "かんろ", "金木犀の香り、高い空、読書の秋", ["#ffe6b8", "#e39a4c", "#fff8e8"], "leaf"),
    (10, 23, "霜降", "そうこう", "紅葉、霜の朝、ハロウィンの灯り", ["#4a1f1f", "#c4572f", "#ffd27a"], "maple"),
    (11, 7, "立冬", "りっとう", "木枯らし、温かい飲み物、冬の気配", ["#3c3a46", "#8a7f86", "#ffd9b0"], "maple"),
    (11, 22, "小雪", "しょうせつ", "初雪の便り、マフラー、イルミネーション", ["#22304f", "#7d8db3", "#fff1d6"], "snow"),
    (12, 7, "大雪", "たいせつ", "降り積もる雪、街の灯り、クリスマスを待つ", ["#14203f", "#3c5a8f", "#ffe7a3"], "snow"),
    (12, 21, "冬至", "とうじ", "いちばん長い夜、柚子湯、キャンドル", ["#1a1830", "#4b3a5e", "#ffd36b"], "candle"),
]

def _nth_weekday(y, m, weekday, n):
    d = dt.date(y, m, 1); d += dt.timedelta((weekday - d.weekday()) % 7); return d + dt.timedelta(weeks=n - 1)

def events(day):
    """Seasonal events whose window contains `day` (most specific first)."""
    y = day.year
    def rng(m1, d1, m2, d2): return dt.date(y, m1, d1) <= day <= dt.date(y, m2, d2)
    ev = []
    if rng(12, 18, 12, 25): ev.append(("クリスマス", "聖夜、プレゼント、ふたりの約束、ベル"))
    if rng(12, 29, 12, 31): ev.append(("大晦日", "年越し、除夜の鐘、今年いちばんのありがとう"))
    if rng(1, 1, 1, 4): ev.append(("お正月", "初日の出、初詣、新しい年の願い"))
    adult = _nth_weekday(y, 1, 0, 2)
    if adult - dt.timedelta(5) <= day <= adult: ev.append(("成人の日", "大人になる日、振袖、これからの道"))
    if rng(2, 1, 2, 3): ev.append(("節分", "豆まき、鬼は外、福は内"))
    if rng(2, 7, 2, 14): ev.append(("バレンタイン", "チョコレート、言えなかった気持ち"))
    if rng(2, 28, 3, 3): ev.append(("ひな祭り", "桃の花、ひなあられ"))
    if rng(3, 8, 3, 14): ev.append(("ホワイトデー", "お返し、春の告白"))
    if rng(3, 1, 3, 20): ev.append(("卒業", "制服、校舎、さよならとありがとう"))
    if rng(3, 25, 4, 10): ev.append(("お花見", "満開の桜、夜桜、花見団子"))
    if rng(4, 1, 4, 8): ev.append(("入学・新生活", "はじめての道、新しい友だち"))
    mom = _nth_weekday(y, 5, 6, 2)
    if mom - dt.timedelta(6) <= day <= mom: ev.append(("母の日", "カーネーション、ありがとう"))
    if rng(6, 10, 7, 15): ev.append(("梅雨", "傘、雨音、紫陽花"))
    if rng(7, 1, 7, 7): ev.append(("七夕", "織姫と彦星、天の川、短冊"))
    if rng(7, 20, 8, 20): ev.append(("夏祭り・花火", "浴衣、屋台、打ち上げ花火"))
    if rng(8, 12, 8, 16): ev.append(("お盆", "帰省、送り火、なつかしい人"))
    if rng(9, 15, 10, 5): ev.append(("お月見", "十五夜、月見団子、すすき"))
    if rng(10, 24, 10, 31): ev.append(("ハロウィン", "かぼちゃのランタン、仮装、夜のパレード"))
    if rng(11, 10, 11, 30): ev.append(("紅葉", "もみじ狩り、色づく山、落ち葉の道"))
    return ev

def sekki(day):
    best = None
    for s in SEKKI:
        for y in (day.year - 1, day.year):
            d = dt.date(y, s[0], s[1])
            if d <= day and (best is None or d > best[0]): best = (d, s)
    return best[1]

# Sound rotation (Suno "Style of Music"; English works best, never name real artists)
STYLES = [
    "lo-fi chill hop, soft Rhodes piano, dusty drums, warm vinyl",
    "acoustic folk, fingerpicked guitar, gentle and intimate",
    "J-pop ballad, piano and strings, emotional build to a big chorus",
    "city pop, groovy bass, bright synths, 80s Japanese feel",
    "dreamy indie pop, shimmering guitars, airy reverb",
    "Japanese traditional fusion, koto and shakuhachi with modern beat",
    "cinematic piano, music box, delicate and nostalgic",
]
SEASON_WORD = {"snow": "wintry, sleigh bells", "candle": "wintry, cozy, glowing", "plum": "early spring, hopeful",
               "rain": "rainy, calm", "petal": "spring, sakura, hopeful", "leaf": "fresh green, breezy",
               "sun": "summer, bright", "star": "summer night, starry", "firework": "midsummer, festive",
               "firefly": "late summer, nostalgic", "dew": "early autumn, quiet", "moon": "autumn night, moonlit",
               "maple": "autumn, melancholic"}

def info(day):
    s = sekki(day); ev = events(day); n = day.toordinal()
    instrumental = n % 4 == 0
    vocal = "" if instrumental else (", Japanese female vocal" if n % 2 else ", Japanese male vocal")
    style = f"{STYLES[n % len(STYLES)]}, {SEASON_WORD[s[6]]}{vocal}"
    return {"date": day.isoformat(), "sekki": s[2], "sekki_reading": s[3], "imagery": s[4],
            "palette": s[5], "motif": s[6], "events": [{"name": a, "imagery": b} for a, b in ev],
            "instrumental": instrumental, "style": style}

if __name__ == "__main__":
    print(json.dumps(info(dt.date.fromisoformat(sys.argv[1])), ensure_ascii=False, indent=2))
