"""Checks the rules, the coin and the file reader on made-up prices. Loads nothing, needs nothing: python tests/test_rules.py"""
import os
import random
import sys
import tempfile
from collections import Counter
from xml.etree import ElementTree
from datetime import datetime, timedelta, timezone
from math import exp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import smc_backtest as smc


def weekly(weeks):
    """A daily chart from (open, low, high, close) per week, one rate a day from Monday to Thursday"""
    monday = datetime(2020, 1, 6)
    days = [(monday + timedelta(days=7 * i + d)).date().isoformat() for i in range(len(weeks)) for d in range(4)]
    return smc.Chart('made up', days, [x for week in weeks for x in week])


def random_candles(n, seed, inside=6):
    rnd, price, out = random.Random(seed), 100.0, []
    for i in range(n):
        size = 0.002 * (1 + (i // 40) % 3)  # quiet and wild times
        o = price * exp(rnd.gauss(0, size / 4))
        walk = [o]
        for _ in range(inside):
            walk.append(walk[-1] * exp(rnd.gauss(0, size)))
        out.append((round(o, 2), round(max(walk), 2), round(min(walk), 2), round(walk[-1], 2)))
        price = walk[-1]
    return out


def chart(candles):
    return smc.Chart('random', list(range(len(candles))), tuple(list(side) for side in zip(*candles)))


def daily(n, seed):
    rnd, x, start = random.Random(seed), 0.0, datetime(1990, 1, 1)
    days = [d for d in (start + timedelta(days=i) for i in range(n * 7 // 5)) if d.weekday() < 5 and rnd.random() > 0.03]
    rates = []
    for _ in days:
        x += rnd.gauss(0, 0.006)
        rates.append(round(exp(x), 3))
    return smc.Chart('random', [d.date().isoformat() for d in days], rates)


# 1. Charts drawn by hand, with answers worked out by hand

def breaker_example(top, after):
    weeks = [(104, 103.5, 106, 105.5), (105.5, 105, 108, 107.5), (107.5, 107, 110, 108), (108, 105, 108.5, 105.5), (105.5, 102.5, 106, 103), (102, 101, 102, 101.2),
             (101.2, 101.1, 104, 104), (104, 103.8, 107, 106.8), (106.8, 106.5, top, top - 1.5), (top - 1.5, 105, top - 1.4, 105.5), (105.5, 102.5, 105.8, 102.8),
             (102.8, 100.2, 103, 100.5), (100.5, 99, 100.8, 99.4), (99.4, 99.3, 101.5, 100.9)] + after
    c = weekly(weeks)
    return [(name, right) for (concept, name), up, _, right in smc.follow(c, c.path) if concept == 'breaker' and name in ('breaker', 'mitigation') and not up]


falls = [(100.9, 98.5, 101.2, 98.6)] + [(98.6, 98, 99, 98.2)] * 3
rises = [(100.9, 100.8, 103, 102.9)] + [(102.9, 102.5, 104, 103.5)] * 3
assert breaker_example(111, falls) == [('breaker', True)] and breaker_example(111, rises) == [('breaker', False)]
assert breaker_example(108, falls) == [('mitigation', True)] and breaker_example(108, rises) == [('mitigation', False)]


def block_example(last):
    """High at 110, low at 101 in the falling candle from 102 to 101.2, a rally to 111, back into the block at 101.8"""
    c = weekly([(104, 103.5, 106, 105.5), (105.5, 105, 108, 107.5), (107.5, 107, 110, 108), (108, 105, 108.5, 105.5), (105.5, 102.5, 106, 103), (102, 101, 102, 101.2),
                (101.2, 101.1, 104, 104), (104, 103.8, 107, 106.8), (106.8, 106.5, 111, 109.5), (109.5, 105, 109.6, 105.5), (105.5, 101.8, 105.8, 102.8)] + last)
    return [(name, right) for (concept, name), up, _, right in smc.follow(c, c.path) if concept == 'order block' and up]


assert block_example([(102.8, 102.5, 112, 111.5)]) == [('returned', 1), ('all', True), ('broke structure', True)]
assert block_example([(102.8, 100.5, 103, 101)]) == [('returned', 1), ('all', False), ('broke structure', False)]
assert block_example([(102.8, 101, 111, 104)]) == [('returned', 1), ('all', None), ('broke structure', None)]  # exactly at both lines: open


def gap_example(last, years=1):
    """The first week ends its climb at 101, the third never falls below 103: a gap. Price rises to 107 and comes back to 102.5."""
    c = weekly([(100, 99, 101, 100.5), (100.8, 100.6, 104, 103.8), (104, 103, 106, 105), (105, 104, 107, 106), (106, 102.5, 106, 104), last] + [(last[3],) * 4] * 52 * years)
    return {name: right for (concept, name), up, step, right in smc.follow(c, c.path, True) if concept == 'fvg' and up and step in (12, 17) and ',' not in name}


gap = {'returned': 1, 'half': 0, 'filled': 0, 'filled 1': 0, 'filled 4': 0, 'filled 13': 0, 'holds': True}
assert gap_example((104, 103.9, 108, 107.5)) == gap
gap.update({'half': 1, 'filled': 1, 'filled 4': 1, 'filled 13': 1, 'holds': False})
assert gap_example((104, 100.5, 104.2, 101)) == gap
gap['holds'] = None  # exactly at both lines: the gap is filled, but neither passed nor broken
assert gap_example((104, 101, 107, 103)) == gap
gap.update(dict.fromkeys(list(gap)[:6]), holds=False)  # too recent: no year has passed yet
assert gap_example((104, 100.5, 104.2, 101), 0) == gap

pullback = weekly([(104, 103, 105, 104), (104, 103.5, 107, 106.5), (106.5, 106, 110, 108), (108, 105, 109, 105.5), (105.5, 102, 106, 103), (103, 100, 104, 103.5),
                   (103.5, 103, 108, 107.5), (107.5, 107, 114, 113.5), (113.5, 113, 120, 118), (118, 107, 118.5, 108), (108, 107.8, 116, 115), (115, 114, 121, 120),
                   (120, 106, 120.5, 107), (107, 101, 107.5, 102), (102, 99, 103, 99.5), (99.5, 98, 101, 98.5), (98.5, 97, 99, 98), (98, 97.5, 99.5, 98)])
found = sorted((name, pullback.times[t], right) for (concept, name), up, t, right in smc.follow(pullback, pullback.path) if concept == 'ote')
assert found == [('62%', '2020-03-10', 1), ('62%', '2020-03-31', 0), ('70.5%', '2020-03-31', 0), ('70.5%', '2020-03-31', 0), ('79%', '2020-03-31', 0), ('79%', '2020-04-07', 0),
                 ('inside', '2020-03-10', 1), ('inside', '2020-03-31', 0)], found

x = [5, 1, 2, 4, 3, 2, 5, 6, 4, 3.5, 7, 8]
labels = [case for case in smc.strong_weak(None, (x, x, x, x), k=2) if case[0] == 'first']
assert labels[:2] == [('first', True, 7, 1), ('first', True, 9, 1)], labels
x = [4, 5, 3, 2, 3, 4, 1, 1.5, 2, 6, 5]
assert smc.strong_weak(None, (x, x, x, x), k=2)[-2] == ('first', False, 8, 0)


def flat(x):
    return smc.View(x, x, x, x, x, x, x)


a = [1, 2, 1, 3, 1, 0.5, 0.4]
cases = {name: right for name, _, right in smc.smt_divergence(flat(a), flat([1, 2, 1, 1.9, 1, 1.5, 0.4]), k=1)}
assert cases['share'] == 1 and cases[1] == 0.5  # market a fell, market b rose
assert smc.smt_divergence(flat(a), flat([1, 2, 1, 1.5, 2.1, 1, 0.4]), k=1)[0] == ('share', 4, 0), 'made the high one day later'
assert smc.smt_divergence(flat(a), flat([1, 2, 1, 1.5, 2.0, 1, 0.4]), k=1)[0] == ('share', 4, 1), 'exactly the old high is not a new one'


def sweep_example(close):
    """Two rates per candle: a high of 100 in candle 2; candle 4 goes to 101 and ends at `close`"""
    c = smc.Chart('made up', list(range(6)), ([97, 98, 99, 98, 101, 99], [98, 100, 99, 98, 101, 99], [97, 98, 99, 98, 99, 98], [98, 100, 99, 98, close, 98]))
    v = c.views(c.path)[0]
    return [case[2] for case in smc.liquidity_sweep(c, v, k=1) if case[0] in ('share', 1)]


assert sweep_example(99) == [1, 1] and sweep_example(100) == [1, 1] and sweep_example(100.5) == [0]

highs = [100 + (i == 3) for i in range(20)]
lows, closes = [90] * 20, [95] * 20
assert list(smc.turtle_soup(highs + [102], lows + [94], closes + [99])) == [(20, False)], 'new high, closes back below the old one: sell'
assert not list(smc.turtle_soup(highs + [102], lows + [94], closes + [101.5])), 'closed above it: no trade'
assert list(smc.turtle_soup(highs + [102, 101], lows + [94, 94], closes + [101.5, 99], plus_one=True)) == [(21, False)]
assert not list(smc.turtle_soup([100] * 18 + [101, 100] + [102], lows + [94], closes + [99])), 'the old high is too young'
print('Hand-made charts: every answer as worked out')


# 2. The order block again, written slowly from the rules in words

def slow_blocks(c, up):
    """[(step of the return, kind, right)]"""
    s = 1 if up else -1
    _, h, l, close = c.path
    if not up:
        h, l = [-x for x in l], [-x for x in h]
    close = [s * x for x in close]
    O, H, L, C = c.candles(c.path)
    if up:
        weeks = list(zip(O, H, L, C))
    else:
        weeks = [(-o, -lo, -hi, -cl) for o, hi, lo, cl in zip(O, H, L, C)]
    n, out, seen = len(weeks), [], set()
    is_high = [2 <= i < n - 2 and all(weeks[i][1] > weeks[x][1] for x in (i - 2, i - 1, i + 1, i + 2)) for i in range(n)]
    is_low = [2 <= i < n - 2 and all(weeks[i][2] < weeks[x][2] for x in (i - 2, i - 1, i + 1, i + 2)) for i in range(n)]
    for b in range(n):
        before = [i for i in range(b) if is_high[i]]
        if not is_low[b] or not before:
            continue
        falling = [i for i in range(before[-1] + 1, b + 1) if weeks[i][3] < weeks[i][0]]
        if not falling:
            continue
        block = falling[-1]
        low, high = weeks[block][2], weeks[block][1]
        away = [i for i in range(b + 2, min(n, b + 53)) if weeks[i][3] > high]
        if not away or any(weeks[i][3] < low for i in range(b + 1, away[0] + 1)):
            continue
        end = c.after[away[0]] - 1
        back = [i for i in range(end + 1, len(h)) if c.clock[i] <= c.clock[end] + c.wait and l[i] <= high]
        r = back[0] if back else None
        if (block, r) in seen:
            continue
        seen.add((block, r))
        if r is None:
            continue
        top = max(h[c.first[b + 1]:r])
        kind = 'broke structure' if top > weeks[before[-1]][1] else 'did not'
        right, top = False if l[r] < low else None, max(top, h[r])
        if l[r] >= low:
            for i in range(r + 1, len(h)):
                if c.clock[i] > c.clock[r] + c.wait:
                    break
                if h[i] > top or l[i] < low:
                    right = None if h[i] > top and l[i] < low else h[i] > top
                    break
        out.append((r, kind, right))
    return sorted(out, key=str)


total = 0
for seed in range(12):
    for c in (chart(random_candles(900, seed)), daily(2500, seed)):
        cases = smc.follow(c, c.path)
        for up in (True, False):
            fast = sorted(((s, name, r) for (concept, name), side, s, r in cases if concept == 'order block' and side == up and name in ('broke structure', 'did not')), key=str)
            assert fast == slow_blocks(c, up), (seed, up)
            total += len(fast)
print('Order blocks: %d cases, the same as in the slow recount' % total)


def slow_gaps(c, up):
    """[(row, step, right)] of the fair value gaps, also written slowly from the rules in words"""
    _, h, l, _ = c.path
    _, H, L, _ = c.candles(c.path)
    if not up:
        h, l, H, L = [-x for x in l], [-x for x in h], [-x for x in L], [-x for x in H]
    out, day = [], c.clock
    for third in range(2, len(H)):
        far, near, start = H[third - 2], L[third], c.after[third]
        if near <= far:
            continue
        closed, year = day[start - 1], c.wait
        later = [i for i in range(start, len(h)) if day[i] - closed <= year]
        for name, level, limit in [('returned', near, year), ('half', (far + near) / 2, year), ('filled', far, year)] + [('filled %d' % x, far, year // 52 * x) for x in (1, 4, 13)]:
            reached = any(l[i] <= level and day[i] - closed <= limit for i in later)
            out.append((name, start, int(reached) if day[len(h) - 1] - closed >= year else None))
        back = [i for i in later if l[i] <= near]
        if back:
            r = back[0]
            top = max(h[c.first[third - 1]:r + 1])
            ends = [(h[i] > top, l[i] < far) for i in range(r, len(h)) if day[i] - day[r] <= year and (h[i] > top or l[i] < far)]
            out.append(('holds', r, None if not ends or all(ends[0]) else ends[0][0]))
    return sorted(out, key=str)


total = 0
for seed in range(12):
    for c in (chart(random_candles(900, seed)), daily(2500, seed)):
        for up, v in zip((True, False), c.views(c.path)):
            fast = sorted(smc.fair_value_gap(c, v), key=str)
            assert fast == slow_gaps(c, up), (seed, up)
            total += len(fast)
print('Fair value gaps: %d cases, the same as in the slow recount' % total)


# 3. Nothing looks ahead: a chart that ends earlier gives the same cases up to its end, and no known result changes later on

for seed in range(6):
    both = chart(random_candles(1200, seed)), chart(random_candles(1200, seed + 100))
    compared, changed = smc.look_ahead(list(both) + [daily(2500, seed)], [both])
    assert compared > 5000 and not changed, (compared, changed)

honest = smc.liquidity_sweep
smc.liquidity_sweep = lambda chart, v: [case for case in honest(chart, v) if case[2] != 0]  # keeps only the sweeps that worked
assert smc.look_ahead(both, [])[1], 'a rule that knows the outcome was not noticed'
smc.liquidity_sweep = honest
print('No rule looks ahead, and one that does is noticed')


# 4. Upside down: the same cases, bullish and bearish swapped

def sides(c, only):
    return sorted(((str(row), up, start, right) for row, up, start, right in smc.follow(c, c.path) if (row[0] == 'ote') == only), key=str)


for seed in range(4):
    candles = random_candles(1500, seed)
    down = [(250 - o, 250 - l, 250 - h, 250 - c) for o, h, l, c in candles]
    for only in (False, True):
        assert sides(chart(candles), only) == sorted(((row, not up, start, right) for row, up, start, right in sides(chart(down), only)), key=str)
print('Rising and falling markets are treated alike')


# 5. The coin keeps the size of every move and leaves whole candles

c = chart(random_candles(800, 5))
same, back = c.coin([1.0] * 799), c.coin([-1.0] * 799)
assert max(abs(a - b) for x, y in zip(same, c.path) for a, b in zip(x, y)) < 1e-9
assert all(h >= max(o, e) - 1e-12 and l <= min(o, e) + 1e-12 for o, h, l, e in zip(*back))
assert all(abs((h - l) - (h2 - l2)) < 1e-9 for h, l, h2, l2 in zip(c.path[1], c.path[2], back[1], back[2]))
touched = 0
for seed in range(4):  # few price steps per candle: many highs are exactly equal, and must still be so after the coin has turned everything around
    coarse = [tuple(round(2 * x) / 2 for x in candle) for candle in random_candles(1500, seed)]
    c = chart([(coarse[0][3],) * 4] + coarse[1:])  # the coin never turns the first candle, so it is a flat one here
    touched += sum(a == b for a, b in zip(c.path[1], c.path[1][1:]))
    turned = smc.follow(c, c.coin([-1.0] * 1499))
    assert Counter((row, not up, start, right) for row, up, start, right in turned if row[0] != 'strong weak') == Counter(
        case for case in smc.follow(c, c.path) if case[0][0] != 'strong weak'), seed
assert touched > 300, touched
d = daily(600, 5)
assert all(abs(a - d.path[3][0] + b) < 1e-9 for a, b in zip(d.path[3], d.coin([-1.0] * (len(d.times) - 1))[3]))


def outside(seed):
    """A market that is a coin itself: how many of its rows are called ABOVE or BELOW?"""
    c = chart(random_candles(900, seed))
    smc.prepare([c], [], False)
    coins = [smc.coin_shares(i) for i in range(60)]
    result = smc.Results(smc.market(), coins)
    rows = [result.row(row) for row, _ in smc.MAIN]
    return [smc.verdict(*r[:4]) in ('ABOVE', 'BELOW') for r in rows if r]


flags = [x for seed in range(12) for x in outside(seed)]
assert sum(flags) <= 0.2 * len(flags), 'a random market must stay inside most of the time'
print('The coin: sizes kept, candles whole; in random markets %d of %d rows fell outside their range' % (sum(flags), len(flags)))


svg = smc.picture([('A & B', (120, 47.1, 45.0, 55.0)), ('C < D', (30, 71.0, 45.0, 55.0))], 'E & F', 'your chart', 'G')
assert ElementTree.fromstring(svg).tag.endswith('svg') and svg.count('#ffb259') == 1, 'the picture'


# 6. Files as TradingView and MetaTrader write them

candles = random_candles(400, 1)
hours = [datetime(2024, 3, 1, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(400)]
wanted = [(t,) + c for t, c in zip(hours, candles)]


def rows(form, separator=','):
    return [separator.join([form(t)] + ['%.2f' % x for x in c]) for t, c in zip(hours, candles)]


new_york = timezone(timedelta(hours=-5))
FILES = {
    'TradingView, UNIX time': ('time,open,high,low,close,Volume,Volume MA\n' + '\n'.join(x + ',1200,NaN' for x in rows(lambda t: '%d' % t.timestamp())), 'utf-8'),
    'TradingView, ISO time': ('time,open,high,low,close\r\n' + '\r\n'.join(rows(lambda t: t.astimezone(new_york).isoformat())), 'utf-8'),
    'MetaTrader 5, export bars': ('<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\n'
                                  + '\n'.join(x + '\t900\t0\t2' for x in rows(lambda t: t.strftime('%Y.%m.%d\t%H:%M:%S'), '\t')), 'utf-8'),
    'MetaTrader 5, chart saved as CSV': ('\r\n'.join(x + ',900,0,2' for x in rows(lambda t: t.strftime('%Y.%m.%d,%H:%M'))), 'utf-16'),
    'Binance': ('\n'.join(x + ',1.5,0' for x in rows(lambda t: '%d' % (1000 * t.timestamp()))), 'utf-8'),
    'pandas': (',open_time,open,high,low,close,volume\n' + '\n'.join('%d,%s,7' % (i, x) for i, x in enumerate(rows(str))), 'utf-8'),
    'Dukascopy': ('Gmt time,Open,High,Low,Close,Volume\n' + '\n'.join(x + ',1234.5' for x in rows(lambda t: t.strftime('%d.%m.%Y %H:%M:%S.000'))), 'utf-8'),
    'Dukascopy, local time': ('Local time,Open,High,Low,Close,Volume\n' + '\n'.join(
        x + ',1234.5' for x in rows(lambda t: t.astimezone(new_york).strftime('%d.%m.%Y %H:%M:%S.000 GMT%z'))), 'utf-8'),
    'saved again in a European Excel': ('time;open;high;low;close\n' + '\n'.join(
        ';'.join([t.strftime('%d.%m.%Y %H:%M')] + [('%.2f' % x).replace('.', ',') for x in c]) for t, c in zip(hours, candles)), 'utf-8-sig'),
    'newest first, one row twice, one broken': ('Date;Open;High;Low;Close\n' + '\n'.join(list(reversed(rows(lambda t: t.strftime('%Y-%m-%d %H:%M'), ';'))) + rows(lambda t: t.strftime('%Y-%m-%d %H:%M'), ';')[:1]
                                                + ['2024-02-01 00:00;1;0.5;2;1']).replace('.', ','), 'utf-8'),
}
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, 'chart.csv')
    for name, (text, coding) in FILES.items():
        with open(path, 'wb') as file:
            file.write(text.encode(coding))
        got, bad = smc.read_candles(path)
        assert got == wanted and bad == ('broken' in name), name
    with open(path, 'w') as file:  # daily candles of MetaTrader 5 have no time column
        file.write('<DATE>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>\n' + '\n'.join(
            '\t'.join([(datetime(2020, 1, 1) + timedelta(days=i)).strftime('%Y.%m.%d')] + ['%.2f' % x for x in c] + ['900', '0', '2']) for i, c in enumerate(candles)))
    got, bad = smc.read_candles(path)
    assert [x[1:] for x in got] == candles and got[1][0] == datetime(2020, 1, 2, tzinfo=timezone.utc) and not bad
    gold = [tuple(round(30 * x, 2) for x in c) for c in candles]
    days = [datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=i) for i in range(400)]

    def english(x):
        return format(x, ',.2f')

    def german(x):
        return english(x).replace(',', ' ').replace('.', ',').replace(' ', '.')

    for head, form, write, row in (  # daily files, the close stands first and prices have a thousands separator
            ('"Date","Price","Open","High","Low","Vol.","Change %"', '%m/%d/%Y', english, '"{t}","{c}","{o}","{h}","{l}","","0.1%"'),
            ('"Date","Price","Open","High","Low","Vol.","Change %"', '%d/%m/%Y', english, '"{t}","{c}","{o}","{h}","{l}","","0.1%"'),
            ('"Datum","Zuletzt","Er\u00f6ffn.","Hoch","Tief","Vol.","+/- %"', '%d.%m.%Y', german, '"{t}","{c}","{o}","{h}","{l}","","0,1%"'),
            ('Datum;Zuletzt;Er\u00f6ffn.;Hoch;Tief;Vol.;+/- %', '%d.%m.%Y', german, '{t};{c};{o};{h};{l};;0,1%'),
            ('Date,Close/Last,Volume,Open,High,Low', '%m/%d/%Y', lambda x: '$%.2f' % x, '{t},{c},100,{o},{h},{l}'),
            ('日期,股票代码,开盘,收盘,最高,最低,成交量', '%Y-%m-%d', lambda x: '%.2f' % x, '{t},000001,{o},{c},{h},{l},100'),
            ('ts_code,trade_date,open,high,low,close,pre_close', '%Y%m%d', lambda x: '%.2f' % x, '000001.SZ,{t},{o},{h},{l},{c},1')):
        with open(path, 'w', encoding='utf-8-sig') as file:
            file.write(head + '\n' + '\n'.join(row.format(t=t.strftime(form), **dict(zip('ohlc', map(write, c)))) for t, c in reversed(list(zip(days, gold)))))
        got, bad = smc.read_candles(path)
        assert got == [(t,) + c for t, c in zip(days, gold)] and not bad, head
    hours = [datetime(2026, 1, 5, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(400)]
    for form in (lambda t: '%d/%d/%d %d:00' % (t.month, t.day, t.year, t.hour), lambda t: '%d/%d/%d %d:00' % (t.year, t.month, t.day, t.hour),
                 lambda t: '%d/%d/%d %d:00:00 %s' % (t.month, t.day, t.year, t.hour % 12 or 12, 'PM' if t.hour > 11 else 'AM')):
        with open(path, 'w') as file:  # saved again in Excel: American, Chinese, and with AM and PM
            file.write('time,open,high,low,close\n' + '\n'.join('%s,%s' % (form(t), ','.join(map(str, c))) for t, c in zip(hours, candles)))
        got, bad = smc.read_candles(path)
        assert [x[0] for x in got] == hours and not bad, form(hours[3])
    with open(path, 'w') as file:
        file.write('time,open,high,low,close\n' + '\n'.join('%s,%s' % (t.isoformat() if i % 5 else 'at night', ','.join(map(str, c))) for i, (t, c) in enumerate(zip(hours, candles))))
    try:
        smc.read_candles(path)
    except SystemExit as reason:
        assert '80 of 400 rows could not be read' in str(reason) and 'at night' in str(reason), reason
    else:
        raise AssertionError('a file with holes must be refused')
    old = [datetime(1960, 1, 1, tzinfo=timezone.utc) + timedelta(days=10 * i) for i in range(400)]
    for form in (lambda t: '%d' % ((t - datetime(1970, 1, 1, tzinfo=timezone.utc)).days * 86400), lambda t: t.strftime('%Y%m%d'), lambda t: t.strftime('%Y/%m/%d')):
        with open(path, 'w') as file:  # candles from before 1970
            file.write('time,open,high,low,close\n' + '\n'.join('%s,%s' % (form(t), ','.join(map(str, c))) for t, c in zip(old, candles)))
        got, bad = smc.read_candles(path)
        assert [x[0] for x in got] == old and not bad, form(old[0])
    names = [os.path.join(folder, name) for name in ('stock.csv', 'forex.csv')]
    for name, start in zip(names, (datetime(2024, 1, 2, 14, 30, tzinfo=timezone.utc), datetime(2024, 1, 1, 22, tzinfo=timezone.utc))):
        with open(name, 'w') as file:  # the same trading days, opened at 14:30 and at 22:00 the evening before
            file.write('time,open,high,low,close\n' + '\n'.join('%d,%s' % ((start + timedelta(days=i)).timestamp(), ','.join(map(str, c))) for i, c in enumerate(candles)))
    charts, pairs, notes = smc.own_charts(names)
    assert charts[0].times == charts[1].times and len(pairs) == 1 and pairs[0][0].times[0].date().isoformat() == '2024-01-02', notes
print('Files: %s and daily files of MetaTrader 5, investing.com, Nasdaq, AkShare and Tushare are read alike' % ', '.join(FILES))
print('All checks passed')
