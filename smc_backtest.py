#!/usr/bin/env python3
"""Do smart money concepts (SMC, ICT) beat a coin flip? One file, nothing to install, Python 3.8 or later.

    python smc_backtest.py                  every concept on the Federal Reserve's dollar rates since 1974
    python smc_backtest.py chart.csv        the same rules on your own candles, exported from TradingView or MetaTrader 5
    python smc_backtest.py nq.csv es.csv    two charts that usually move together: SMT divergence is counted too

    --details        every row, not only the main question of each concept
    --coins 200      fewer coin-flip markets: quicker, but a rougher range
    --data ecb       the European Central Bank's rates since 1999 instead of the Fed's
    --svg out.svg    also draw the table as a picture
    --tz NY+7        the clock of a MetaTrader file with candles of 1 hour or less, so that the killzones are counted too

A coin-flip market has the same moves as the real one, each as large as it was and at its own time, but a coin decides the
direction. If the real result lies inside the range of 95 percent of those markets, it can't be told apart from chance.

Every rule below is written once, for one direction. The other direction is the same chart turned upside down.
The rates of the central banks are logarithms, so that a move up and the same move down have the same size. Your own candles are
whole numbers of the smallest price step in the file: prices that only touch a level still only touch it after a coin flip.
"""
import argparse
import csv
import io
import os
import random
import re
import sys
import time
from bisect import bisect_right
from collections import Counter, namedtuple
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from heapq import heappop, heappush
from itertools import accumulate
from math import ceil, exp, floor, log, sqrt
from multiprocessing import Pool
from operator import itemgetter, mul, neg

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = 'github.com/FibAlgo/smart-money-concepts-backtest'
SEED = 20261223
View = namedtuple('View', 'h l c O H L C')  # highs, lows and closes of the steps, then the candles


# --- the rules -------------------------------------------------------------------------------------------------------
# Each one returns cases: (name of the row, step on which the case starts, 1 right / 0 wrong / None open).
# Open means: too recent to know, nothing happened in time, or both ends were touched inside one candle.

def blocks(v, k, body=False):
    """Bullish order blocks: the last falling candle between a swing high and the swing low that follows it.

    A swing low is lower than the k candles before it and the k after it. The block reaches from the low to the high of its candle.
    Gives (block candle, swing low, older swing high, lower edge, upper edge).
    """
    O, H, L, C, top = v.O, v.H, v.L, v.C, None
    for b in range(k, len(H) - k):
        if top is not None and L[b] < min(L[b - k:b]) and L[b] < min(L[b + 1:b + k + 1]):
            j = b
            while j > top and C[j] >= O[j]:
                j -= 1
            if j > top:
                yield (j, b, top, C[j], O[j]) if body else (j, b, top, L[j], H[j])
        if H[b] > max(H[b - k:b]) and H[b] > max(H[b + 1:b + k + 1]):
            top = b


def first_past(v, start, end, above, below):
    """True: price goes above first. False: below. None: neither, or both in the same candle."""
    for i in range(start, end):
        up, down = v.h[i] > above, v.l[i] < below
        if up or down:
            return None if up and down else up
    return None


def order_block(chart, v, k=2, body=False, wait=None):
    """Price leaves a bullish block, comes back to it and then makes a new high before it falls through the block."""
    out, seen, wait = [], set(), wait or chart.wait
    first, after, clock, steps = chart.first, chart.after, chart.clock, len(v.c)
    for j, b, a, low, high in blocks(v, k, body):
        # left: the first candle that closes above the block once the swing low is known, with no close below the block before
        w = next((w for w in range(b + 1, min(len(v.C), b + 53)) if v.C[w] < low or w >= b + k and v.C[w] > high), None)
        if w is None or v.C[w] < low:
            continue
        start, limit = after[w], clock[after[w] - 1] + wait
        r = next((i for i in range(start, bisect_right(clock, limit)) if v.l[i] <= high), None)
        if (j, r) in seen:
            continue
        seen.add((j, r))
        out.append(('returned', start, 1 if r is not None else 0 if clock[steps - 1] > limit else None))
        if r is None:
            continue
        top = max(v.h[first[b + 1]:r])
        kind = 'broke structure' if top > v.H[a] else 'did not'
        holds = False if v.l[r] < low else first_past(v, r + 1, bisect_right(clock, clock[r] + wait), max(top, v.h[r]), low)
        out += [('all', r, holds), (kind, r, holds)]
    return out


def breaker_block(chart, v, k=2):
    """A bullish block that worked once and then failed at a close. Price comes back to it from below and turns down again.

    Breaker: price had passed the older high before the block failed. Mitigation block: it had not.
    """
    out, first, after, clock, steps = [], chart.first, chart.after, chart.clock, len(v.c)
    for j, b, a, low, high in blocks(v, k):
        worked, failed = False, None
        for w in range(b + 1, min(len(v.C), b + 53)):
            if v.C[w] < low:
                failed = w if worked and w > b + k else None
                break
            worked = worked or v.C[w] > high
        if failed is None:
            continue
        start, limit = after[failed], clock[after[failed] - 1] + chart.wait
        r = next((i for i in range(start, bisect_right(clock, limit)) if v.h[i] >= low), None)
        out.append(('returned', start, 1 if r is not None else 0 if clock[steps - 1] > limit else None))
        if r is None:
            continue
        bottom = min(v.l[first[failed]:r + 1])
        through = True if v.h[r] > high else first_past(v, r + 1, bisect_right(clock, clock[r] + chart.wait), high, bottom)
        turned = None if through is None else not through
        out += [('both', r, turned), ('breaker' if max(v.H[b + 1:failed + 1]) > v.H[a] else 'mitigation', r, turned)]
    return out


def fair_value_gap(chart, v, wait=None, big=False, closed=False):
    """A bullish gap: the low of a candle lies above the high of the candle two before it. It is known once that candle has closed.

    Filled: within the time limit price comes back through the whole gap, to the high of the first candle. Touching it is enough.
    Holds: once price is back at the gap, it makes a new high before it falls below the gap.
    big: only gaps at least half as high as the candle in the middle. closed: only if that candle closed above the high of the first one.
    """
    out, wait, clock, after = [], wait or chart.wait, chart.clock, chart.after

    def reach(level, start, end):
        return next((t for t in range(start, end) if v.l[t] <= level), end)

    for i in range(2, len(v.H)):
        low, high = v.H[i - 2], v.L[i]
        if high <= low or big and 2 * (high - low) < v.H[i - 1] - v.L[i - 1] or closed and v.C[i - 1] <= low:
            continue
        start, known = after[i], clock[after[i] - 1]
        end, over = bisect_right(clock, known + wait), clock[-1] >= known + wait  # over: the whole time limit lies inside the data
        r = reach(high, start, end)
        half = reach((low + high) / 2, r, end)
        full = reach(low, half, end)
        out += [(name, start, int(t < end) if over else None) for name, t in (('returned', r), ('half', half), ('filled', full))]
        out += [('filled %d' % x, start, int(full < bisect_right(clock, known + wait * x // 52)) if over else None) for x in (1, 4, 13)]
        if r < end:
            top = max(v.h[chart.first[i - 1]:r + 1])
            out.append(('holds', r, False if v.l[r] < low else first_past(v, r + 1, bisect_right(clock, clock[r] + wait), top, low)))
    return out


def won(move):
    return 1 if move > 0 else 0.5 if move == 0 else 0


def short_trade(v, start, entry, stop, reward):
    """1: the target is touched before the stop. No time limit, no costs."""
    goal = entry - reward * (stop - entry)
    for i in range(start, len(v.c)):
        lost, reached = v.h[i] >= stop, v.l[i] <= goal
        if lost or reached:
            return None if lost and reached else int(reached)
    return None


def liquidity_sweep(chart, v, k=5):
    """A swing high with k lower highs on each side is passed for the first time. The candle closes back at or below it: a sweep.

    Afterwards price is on the reversal side when it closes below the close of the sweep candle.
    """
    H, C, n, waiting, out = v.H, v.C, len(v.H), [], []
    for j in range(2 * k + 1, n):
        i = j - k - 1  # candle j - 1 was the k-th one to its right
        if H[i] > H[i - 1] and H[i] > H[i + 1] and H[i] > max(H[i - k:i]) and H[i] > max(H[i + 1:j]):
            heappush(waiting, H[i])
        while waiting and waiting[0] < H[j]:
            level, start = heappop(waiting), chart.after[j] - 1
            out.append(('share', start, int(C[j] <= level)))
            if C[j] > level:  # closed past it: a break
                out.append(('break', start, won(C[j + 4] - C[j]) if j + 4 < n else None))
                continue
            out += [(a, start, won(C[j] - C[j + a]) if j + a < n else None) for a in (1, 2, 4, 8, 12)]
            out += [('through %d' % a, start, int(max(C[j + 1:j + a + 1]) > level) if j + a < n else None) for a in (4, 12)]
            out += [('target %d' % m, start, short_trade(v, start + 1, C[j], H[j], m)) for m in (1, 2)]
    return out


def ote(chart, v, k=2, levels=(.62, .705, .79)):
    """Price breaks an old swing high, then gives back 62, 70.5 or 79 percent of the leg. Does it make a new high before it loses the low?

    v holds plain prices here, because the percentages are measured on the chart as you see it.
    """
    h, l, c, H, first, after, clock = v.h, v.l, v.c, v.H, chart.first, chart.after, chart.clock
    found, steps, m, tiny = [{} for _ in levels], len(c), len(levels), 1e-9
    for a in range(k, len(H) - k):
        if H[a] <= max(H[a - k:a]) or H[a] <= max(H[a + 1:a + k + 1]):
            continue
        old = h.index(H[a], first[a], after[a])
        last, b = clock[old] + chart.wait, after[a + k]
        while b < steps and clock[b] <= last and h[b] <= H[a]:
            b += 1
        if b >= steps or clock[b] > last:
            continue
        low = min(l[old + 1:b + 1])  # the leg runs from here to the highest price since
        bottom = l.index(low, old + 1, b + 1)
        high = max(h[bottom:b + 1])
        size, limit, todo, held, t, fresh = high - low, clock[b] + chart.wait, 0, [], b, True
        while True:
            x = c[t] if fresh else l[t]  # in a candle with a new high, the low may have come first
            while todo < m and x <= high - levels[todo] * size + tiny and clock[t] <= limit:
                held.append((todo, t))
                todo += 1
            t += 1
            if t >= steps or not held and (todo == m or clock[t] > limit):
                for i, t0 in held:
                    found[i][bottom, t0] = None, None
                break
            up, down = h[t] > high, l[t] < low
            if up or down:
                result = None if up and down else int(up)
                for i, t0 in held:
                    r = result if clock[t] - clock[t0] <= chart.wait else None
                    found[i][bottom, t0] = r, r and int(min(l[t0:t]) >= high - levels[-1] * size - tiny)
                held = []
                if down:  # price ran through every line it had not reached yet
                    if clock[t] <= limit:
                        for i in range(todo, m):
                            found[i][bottom, t] = result, result and 0
                    break
                high = max(high, h[t])
                size = high - low
            fresh = up
    out = [('%g%%' % (100 * level), t0, r) for level, cases in zip(levels, found) for (_, t0), (r, _) in cases.items()]
    return out + [('inside', t0, inside) for (_, t0), (_, inside) in found[0].items()]


def smt_divergence(a, b, k=5):
    """Market a makes a higher swing high, market b does not go above its own earlier high around the same two dates (k steps either way).

    The swing is known k steps later, the case starts there. Right: both markets are below that close later on (half, if only one is).
    """
    h, n, out = a.h, len(a.h), []
    swings = [i for i in range(k, n - k) if h[i - 1] < h[i] > h[i + 1] and h[i] > max(h[i - k:i]) and h[i] > max(h[i + 1:i + k + 1])]
    for p, i in zip(swings, swings[1:]):
        if h[i] <= h[p]:
            continue
        old, new, q = max(b.h[p - k:p + k + 1]), max(b.h[i - k:i + k + 1]), i + k
        smt = new <= old
        out.append(('share', q, int(smt)))
        for x in (1, 5, 10, 20, 40) if smt else (10,):
            right = (won(a.c[q] - a.c[q + x]) + won(b.c[q] - b.c[q + x])) / 2 if q + x < n else None
            out.append((x if smt else 'both', q, right))
        if smt:
            out.append(('caught up', q, int(max(b.h[q + 1:q + 21]) > old) if q + 20 < n else None))
            out.append(('hindsight', q, (won(h[i] - a.c[i + 10]) + won(b.h[i] - b.c[i + 10])) / 2 if i + 10 < n else None))
    return out


def next_above(x, y):
    """For every i the first later j with y[j] > x[i], or len(x)."""
    out, waiting = [len(x)] * len(x), []
    if x is y:
        for j, value in enumerate(x):
            while waiting and x[waiting[-1]] < value:
                out[waiting.pop()] = j
            waiting.append(j)
        return out
    for j, value in enumerate(y):
        while waiting and waiting[0][0] < value:
            out[heappop(waiting)[1]] = j
        heappush(waiting, (x[j], j))
    return out


def strong_weak(chart, path, k=50):
    """The labels of SMC indicators. After a close above the last swing high the trend is up: the high is weak, the low is strong.
    After a close below the last swing low it is the other way round. Does price pass the weak line before the strong one?

    A swing high stays unbeaten by the next k highs. A case starts whenever a new swing is known. Both directions are counted here.
    """
    _, h, l, c = path
    n, nl = len(c), list(map(neg, l))
    up, down = next_above(h, h), next_above(nl, nl)
    if h is c:
        close_up, close_down = up, down
    else:
        close_up, close_down = next_above(h, c), next_above(nl, list(map(neg, c)))
    found = [(i + k, True, i) for i in range(n - k) if up[i] > i + k and h[i] > max(h[i + 1:i + k + 1])]
    found += [(i + k, False, i) for i in range(n - k) if down[i] > i + k and l[i] < min(l[i + 1:i + k + 1])]
    turns = []
    for swing in sorted(found):  # highs and lows take turns
        if not turns or turns[-1][1] != swing[1]:
            turns.append(swing)
    breaks = []
    for x, (t, is_high, i) in enumerate(turns):  # a swing can be broken until the next one of its kind is known
        day = close_up[i] if is_high else close_down[i]
        if day < (turns[x + 2][0] if x + 2 < len(turns) else n):
            breaks.append((day, is_high))
    breaks.sort()
    out, last, trend, b = [], {}, None, 0
    for t, is_high, i in turns:
        last[is_high] = i
        while b < len(breaks) and breaks[b][0] <= t:
            trend = breaks[b][1]
            b += 1
        if len(last) < 2 or trend is None:
            continue
        highs, lows = h[last[True]:t + 1], l[last[False]:t + 1]
        top, bottom = last[True] + highs.index(max(highs)), last[False] + lows.index(min(lows))
        place = (c[t] - l[bottom]) / (h[top] - l[bottom])  # 0: price stands at the low, 1: at the high
        weak, strong = (up[top], down[bottom]) if trend else (down[bottom], up[top])
        right = None if weak == strong else int(weak < strong)
        place = place if trend else 1 - place
        near = 'near strong' if place < 0.4 else 'halfway' if place <= 0.6 else 'near weak'
        out += [('first', trend, t, right), (near, trend, t, right)]
    return out


def turtle_soup(H, L, C, plus_one=False, look=20):
    """A new 20-candle high fails. Turtle Soup: the same candle closes back below the old high, which is at least 4 candles old.
    Plus One: it closes at or above the old high, at least 3 candles old, and the next candle closes back below. Lows are mirrored.

    Gives (candle on which the trade starts, bullish?). A candle that does it on both sides is left out.
    """
    for t in range(look, len(C) - plus_one):
        top, bottom = max(H[t - look:t]), min(L[t - look:t])
        high, low, end = H[t] > top, L[t] < bottom, C[t + plus_one]
        if not (high or low):
            continue
        age = 3 if plus_one else 4
        short = high and end < top and (not plus_one or C[t] >= top) and top not in H[t - age + 1:t]
        long = low and end > bottom and (not plus_one or C[t] <= bottom) and bottom not in L[t - age + 1:t]
        if short != long:
            yield t + plus_one, long


def quarterly(rates):
    """Quarterly Theory on one daily series {day: rate}: the second quarter moves one way, the third the other way.

    Week: Monday to Thursday are the quarters. Month: its first four Monday-to-Friday weeks. Year: the calendar quarters.
    Gives (row, group for the coin, right?).
    """
    day, last = timedelta(days=1), max(rates)

    def turned(a, b, c):
        return None if None in (a, b, c) or a == b or b == c else (b - a) * (c - b) < 0

    for monday in sorted({d - d.weekday() * day for d in rates}):
        if monday >= date(1974, 1, 1):
            yield 'week', monday, turned(*(rates.get(monday + i * day) for i in range(3)))
    for year, month in sorted({(d.year, d.month) for d in rates if d.year >= 1974 and (d.year, d.month) < (last.year, last.month)}):
        monday = date(year, month, 1)
        monday += (7 - monday.weekday()) % 7 * day
        ends = [next((rates[monday + i * day] for i in range(7 * w + 4, 7 * w - 1, -1) if monday + i * day in rates), None) for w in range(4)]
        if None not in ends and any(monday - i * day in rates for i in range(1, 11)):
            yield 'month', (year, month), turned(*ends[:3])
    for year in range(1974, last.year):
        ends = [max((d for d in rates if d.year == year and (d.month - 1) // 3 == q), default=None) for q in range(4)]
        if None not in ends:
            yield 'year', year, turned(*(rates[d] for d in ends[:3]))


# --- killzones -------------------------------------------------------------------------------------------------------

WINDOWS = {'Asia': (20, 4), 'London': (2, 3), 'New York': (7, 3)}  # first hour on a New York clock, length in hours
SESSIONS = (('Asia', 'London'), ('London', 'New York'))


def killzones(chart, path):
    """A window passes the high or the low of the window before it, but not both. Right: its last candle closes back inside.

    A close exactly at the old high or low is inside. The case is known when the first candle after the window opens.
    """
    _, h, l, c = path
    out = []
    for (pair, move), a, b, first, end in chart.nights:
        top, bottom, last = max(h[a:b]), min(l[a:b]), c[end - 1]
        over, under = max(h[first:end]) > top, min(l[first:end]) < bottom
        if over != under:
            out.append(((pair, move), under, end, int(last <= top if over else last >= bottom)))
        if not move:
            out += [((pair, 'one side'), True, end, int(over != under)), ((pair, 'both sides'), True, end, int(over and under))]
    return out


def windows(times):
    """Every stretch of 3 or 4 hours on a New York clock that has candles: {(hour of the day in which it starts, length): stretches}.

    A stretch is [number of its first hour, first candle, the candle after its last one, how many of its hours have candles, the last such hour].
    """
    out, start_of_time = {}, datetime(1970, 1, 1)
    for i, t in enumerate(times):
        now = (on_clock('NY', t) - start_of_time) // timedelta(hours=1)
        for length in (3, 4):
            for start in range(now - length + 1, now + 1):
                found = out.setdefault((start % 24, length), [])
                if not found or found[-1][0] != start:
                    found.append([start, i, i, 0, None])
                one = found[-1]
                one[2] = i + 1
                if one[4] != now:
                    one[3:] = one[3] + 1, now
    return out


def night_pairs(times, moves):
    """The pairs of windows to count: ((names, hours moved), first candle of the first window, the candle after it, the same two for the second).

    Both belong to the same night, and the file holds a candle before the first window and one after the second.
    """
    found, out = windows(times), []
    for pair, hours in moves.items():
        (one, long), (two, short) = (WINDOWS[name] for name in pair)
        for move in hours:
            before = {x[0]: x[1:3] for x in found.get(((one + move) % 24, long), ())}
            for start, first, end, _, _ in found.get(((two + move) % 24, short), ()):
                a, b = before.get(start - (two - one) % 24, (0, 0))
                if a and end < len(times):
                    out.append(((pair, move), a, b, first, end))
    return out


def open_hours(times):
    """{pair: [0 and every number of hours by which both windows can be moved without running into a time when the market is closed]}"""
    whole = {}
    for (start, length), found in windows(times).items():
        found = [x[3] == length for x in found if x[1] and x[2] < len(times)]
        whole[start, length] = sum(found) >= 0.9 * len(found) > 0
    return {pair: [0] + [move for move in range(1, 24) if all(whole.get(((WINDOWS[name][0] + move) % 24, WINDOWS[name][1])) for name in pair)]
            for pair in SESSIONS}


# --- clocks ----------------------------------------------------------------------------------------------------------

CLOCKS = {'UTC': 0, 'GMT': 0, 'LONDON': 0, 'NY': -5}  # hours from UTC; London and New York add one in summer
FILE_TIME = timezone(timedelta(0), 'not named')  # a file that names no time zone is read as UTC until --tz says better


def sunday(year, month, n):
    """The n-th Sunday of a month. 0 is the last one of the month before."""
    first = datetime(year, month, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


@lru_cache(maxsize=None)
def summer(city, year):
    """When summer time starts and ends, in UTC"""
    if city == 'NY':
        start, end = (sunday(year, 3, 2), sunday(year, 11, 1)) if year > 2006 else (sunday(year, 4, 1), sunday(year, 11, 0))
        return start + timedelta(hours=7), end + timedelta(hours=6)
    return sunday(year, 4, 0) + timedelta(hours=1), sunday(year, 11, 0) + timedelta(hours=1)


def on_clock(city, t):
    """What a clock in that city shows at the time t, which is in UTC"""
    t = t.replace(tzinfo=None)
    saving = city in ('NY', 'LONDON') and summer(city, t.year)[0] <= t < summer(city, t.year)[1]
    return t + timedelta(hours=CLOCKS[city] + saving)


def to_utc(clock, t):
    """The time t of a file, read on the clock that --tz names"""
    city, plus = clock
    shown = t.replace(tzinfo=None) - plus
    for saving in (1, 0):
        utc = shown - timedelta(hours=CLOCKS[city] + saving)
        if on_clock(city, utc) == shown:
            break
    return utc.replace(tzinfo=timezone.utc)


def read_clock(text):
    """'NY+7' is a clock that always shows 7 hours more than New York"""
    found = re.fullmatch(r'(UTC|GMT|NY|LONDON)(?:([+-])(\d\d?)(?::([0-5]\d))?)?', text.strip().upper().replace('AMERICA/NEW_YORK', 'NY').replace('EUROPE/LONDON', 'LONDON'))
    if not found:
        raise argparse.ArgumentTypeError('%s is no clock this script knows. Write for example NY+7, LONDON+2, UTC+3 or NY' % text)
    city, sign, hours, minutes = found.groups()
    return city, timedelta(hours=int(hours or 0), minutes=int(minutes or 0)) * (-1 if sign == '-' else 1)


def week_starts(times):
    """The clock time of the first candle after every break of more than a day, the two most frequent ones"""
    seen = Counter(b.strftime('%H:%M') for a, b in zip(times, times[1:]) if b - a > timedelta(days=1))
    return ' and '.join('%s (%s)' % (t, '%d times' % n if n > 1 else 'once') for t, n in seen.most_common(2))


def open_killzones(chart, minutes, zoned, clock):
    """Get the killzones of a chart ready if its candles are short enough and its time zone is known. Gives what the reader should know."""
    if minutes > 60:
        return ['  Killzones left out: they need candles of 1 hour or less.']
    opens = 'Forex opens on Sunday at 17:00 in New York, gold and US futures at 18:00.'
    if not zoned and not clock:
        starts = week_starts(chart.times)
        return ['  Killzones left out: the times in this file do not say in which time zone they are. MetaTrader writes the clock of your broker\'s server. Name it:\n'
                '    --tz NY+7      7 hours ahead of New York all year: a forex week starts at 00:00, as with many brokers\n'
                '    --tz LONDON+2  2 hours ahead of London all year: summer time starts on the European date\n'
                '    --tz UTC+3     no summer time' + ('\n    The weeks in this file start at %s. %s' % (starts, opens) if starts else '')]
    chart.count_windows(open_hours(chart.times))
    starts = week_starts([on_clock('NY', t) for t in chart.times])
    return (['  The times in this file name their time zone, so --tz is not needed and not used.'] if zoned and clock else []) + (
        ['  Check the clock: on a New York clock, the weeks in this file start at %s. %s\n'
         '  If that is not when your market opens, the time zone is wrong, and so are the killzones.' % (starts, opens)] if starts else [])


# --- charts and coins ------------------------------------------------------------------------------------------------

class Chart:
    """One market.

    step     the smallest thing we can see: one daily rate of a central bank, or one candle of your file
    candle   steps first[i] to after[i] - 1: a week of daily rates (at least three), or again one candle of your file
    clock    calendar days or candle numbers; a case may stay open for `wait` of them, which is 52 weeks or 52 candles
    """
    def __init__(self, name, times, prices, concepts=None):
        self.name, self.times, self.prices, self.concepts = name, times, prices, concepts
        self.flat = not isinstance(prices, tuple)
        self.moves, self.nights = None, []
        if self.flat:
            p = [log(x) for x in prices]
            self.path, self.shape = (p, p, p, p), [b - a for a, b in zip(p, p[1:])]
            self.clock, self.wait, weeks = [date.fromisoformat(d).toordinal() for d in times], 364, {}
            for i, day in enumerate(self.clock):
                weeks.setdefault((day - 1) // 7, []).append(i)
            weeks = [w for w in weeks.values() if len(w) >= 3]
            self.first, self.after = [w[0] for w in weeks], [w[-1] + 1 for w in weeks]
        else:
            digits = next((d for d in range(10) if all(round(x, d) == x for side in prices for x in side)), 10)
            o, h, l, c = self.path = tuple([round(x * 10 ** digits) for x in side] for side in prices)
            self.shape = [(o1 - q, h1 - q, l1 - q, c1 - q) for o1, h1, l1, c1, q in zip(o[1:], h[1:], l[1:], c[1:], c)]
            n = len(c)
            self.clock, self.wait, self.first, self.after = range(n), 52, range(n), range(1, n + 1)

    def coin(self, signs):
        """The same chart after every step has kept its direction (1) or was turned around (-1), its gap included."""
        if self.flat:
            p = list(accumulate(map(mul, self.shape, signs), initial=0.0))
            return p, p, p, p
        o, h, l, c = ([side[0]] for side in self.path)
        q = c[0]
        for (a, b, d, e), sign in zip(self.shape, signs):
            if sign > 0:
                o.append(q + a), h.append(q + b), l.append(q + d)
                q += e
            else:
                o.append(q - a), h.append(q - d), l.append(q - b)
                q -= e
            c.append(q)
        return o, h, l, c

    def cut(self, end):
        """The same chart, ended before step `end`."""
        prices = self.prices[:end] if self.flat else tuple(side[:end] for side in self.prices)
        chart = Chart(self.name, self.times[:end], prices, self.concepts)
        if self.moves:
            chart.count_windows(self.moves)
        return chart

    def count_windows(self, moves):
        """Count the killzones too, at their own hours and moved by all these numbers of hours"""
        self.moves, self.nights = moves, night_pairs(self.times, moves)

    def candles(self, path):
        if not self.flat:
            return path
        cut = [path[3][a:b] for a, b in zip(self.first, self.after)]
        return [w[0] for w in cut], [max(w) for w in cut], [min(w) for w in cut], [w[-1] for w in cut]

    def views(self, path):
        """The chart as it is, and upside down."""
        def turn(x):
            return list(map(neg, x))
        O, H, L, C = self.candles(path)
        _, h, l, c = path
        if self.flat:
            p = turn(c)
            return View(c, c, c, O, H, L, C), View(p, p, p, turn(O), turn(L), turn(H), turn(C))
        o, h2, l2, c2 = turn(O), turn(l), turn(h), turn(c)
        return View(h, l, c, O, H, L, C), View(h2, l2, c2, o, h2, l2, c2)


def follow(chart, path, details=False):
    """All cases on one chart: (row, bullish?, step, right / wrong / None). A row is (concept, name)."""
    out, wanted = [], chart.concepts

    def rule(concept, cases, bullish):
        out.extend(((concept, name), bullish, start, right) for name, start, right in cases)

    for up, v in zip((True, False), chart.views(path)):
        if not wanted or 'sweep' in wanted:
            rule('sweep', liquidity_sweep(chart, v), not up)
        if not wanted or 'block' in wanted:
            rule('order block', order_block(chart, v), up)
            rule('breaker', breaker_block(chart, v), not up)
            gaps = fair_value_gap(chart, v)
            rule('fvg', gaps if details else [case for case in gaps if case[0] in ('filled', 'holds')], up)
            if details:
                for name, settings in (('body', {'body': True}), ('swings of 3', {'k': 3}), ('half the time', {'wait': chart.wait // 2})):
                    rule('order block', [(name, s, r) for row, s, r in order_block(chart, v, **settings) if row == 'all'], up)
                for name, settings in (('big', {'big': True}), ('closed', {'closed': True}), ('half the time', {'wait': chart.wait // 2})):
                    rule('fvg', [('%s, %s' % (row, name), s, r) for row, s, r in fair_value_gap(chart, v, **settings) if row in ('filled', 'holds')], up)
    if not wanted or 'block' in wanted:
        plain = tuple([list(map(exp, path[3]))] * 4) if chart.flat else path
        for up, v in zip((True, False), chart.views(plain)):
            rule('ote', ote(chart, v), up)
        out.extend((('strong weak', name), up, start, right) for name, up, start, right in strong_weak(chart, path))
    if not chart.flat:
        _, H, L, C = path
        for t, up in turtle_soup(H, L, C):
            for x in (1, 4):
                move = (C[t + x] - C[t]) * (1 if up else -1) if t + x < len(C) else 0
                out.append((('turtle', x), up, t, int(move > 0) if move else None))
        out.extend((('killzone', name), up, start, right) for name, up, start, right in killzones(chart, path))
    return out


def follow_pair(pair, paths):
    out = []
    for up, a, b in zip((True, False), *(chart.views(path) for chart, path in zip(pair, paths))):
        for x, y in ((a, b), (b, a)):
            out.extend((('smt', name), not up, start, right) for name, start, right in smt_divergence(x, y))
    return out


def look_ahead(charts, pairs, cuts=5):
    """Does a rule use candles from after its signal? Cut the charts off at five points and count again. Every case that had started
    by then must still be there, no other may appear, and a result that was known by then must stay the same.

    Gives (cases compared, cases that changed).
    """
    compared = changed = 0
    for group in [(chart,) for chart in charts] + list(pairs):
        def count(group):
            return follow(group[0], group[0].path) if len(group) == 1 else follow_pair(group, [chart.path for chart in group])

        whole, after = count(group), group[0].after
        for x in range(1, cuts + 1):
            end = after[len(after) * x // (cuts + 1)]
            part = [case for case in count([chart.cut(end) for chart in group]) if case[2] < end]
            early = [case for case in whole if case[2] < end]
            now, then = Counter(case[:3] for case in part), Counter(case[:3] for case in early)
            result = Counter(case for case in part if case[3] is not None) - Counter(early)
            changed += sum((now - then).values()) + sum((then - now).values()) + sum(result.values())
            compared += len(part)
    return compared, changed


def shares(cases):
    """{row: percent right}, and the two differences"""
    count = {}
    for row, _, _, right in cases:
        if right is not None:
            c = count.setdefault(row, [0, 0])
            c[0] += 1
            c[1] += right
    out = {row: 100 * right / n for row, (n, right) in count.items()}
    for row, one, other in ((('order block', 'difference'), 'broke structure', 'did not'), (('breaker', 'difference'), 'breaker', 'mitigation')):
        if (row[0], one) in out and (row[0], other) in out:
            out[row] = out[row[0], one] - out[row[0], other]
    return out


WORLD = None  # charts, pairs, the place of every step in the calendar, length of the calendar, details: every process needs them


def prepare(charts, pairs, details):
    global WORLD
    calendar = sorted({t for chart in charts for t in chart.times})
    place = {t: i for i, t in enumerate(calendar)}
    turn = {id(chart): itemgetter(*[place[t] for t in chart.times[1:]]) for chart in charts + [c for pair in pairs for c in pair]}
    WORLD = charts, pairs, turn, len(calendar), details


def market(number=None):
    """All cases of the real market, or of coin-flip market `number`. One coin per day (or candle time) for all charts together."""
    charts, pairs, turn, days, details = WORLD
    if number is None:
        def path(chart):
            return chart.path
    else:
        coin = random.Random(SEED + number).choices((1.0, -1.0), k=days)

        def path(chart):
            return chart.coin(turn[id(chart)](coin))
    cases = [case for chart in charts for case in follow(chart, path(chart), details)]
    return cases + [case for pair in pairs for case in follow_pair(pair, [path(chart) for chart in pair])]


def coin_shares(number):
    return shares(market(number))


def flip(charts, pairs, details, coins, workers):
    """[{row: percent right}] of every coin-flip market"""
    out, began, show = [], time.time(), sys.stderr.isatty()
    with Pool(workers, prepare, (charts, pairs, details)) as pool:
        for done, one in enumerate(pool.imap(coin_shares, range(coins), 2), 1):
            out.append(one)
            if show and done % 10 == 0:
                left = (time.time() - began) / done * (coins - done)
                sys.stderr.write('\r%d of %d coin-flip markets, about %d:%02d left ' % (done, coins, left // 60, left % 60))
    if show:
        sys.stderr.write('\r' + ' ' * 60 + '\r')
    return out


def spread(values):
    """The range that holds the middle 95 percent."""
    v = sorted(values)

    def at(part):
        x = part * (len(v) - 1)
        i = int(x)
        return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)
    return at(0.025), at(0.975)


def group_spread(rows):
    """The same range without making markets, for rules that only ask "does the next move turn?": one coin per group (a day, a week,
    a month) turns all its cases at once. rows: (group, right?)"""
    groups = {}
    for group, right in rows:
        groups[group] = groups.get(group, 0) + (1 if right else -1)
    half = 98 * sqrt(sum(x * x for x in groups.values())) / len(rows)
    return 50 - half, 50 + half


# --- the central banks' rates ----------------------------------------------------------------------------------------

START = {'GBPUSD': '1974-01-02', 'USDJPY': '1974-01-02', 'USDCHF': '1974-01-02', 'USDCAD': '1974-01-02', 'AUDUSD': '1984-01-03',
         'NZDUSD': '1985-04-01', 'USDSEK': '1993-01-04', 'USDNOK': '1993-01-04', 'EURUSD': '1999-01-04'}  # floating since about then
PAIRS = (('EURUSD', 'GBPUSD'), ('AUDUSD', 'NZDUSD'), ('USDJPY', 'USDCHF'))
BANKS = {'fed': ('fed_h10.csv', 'Federal Reserve H.10'), 'ecb': ('ecb.csv', 'European Central Bank, euro reference rates')}


def bank_rates(name):
    """{pair: {day: rate}}"""
    path = os.path.join(HERE, 'data', BANKS[name][0])
    if not os.path.exists(path):
        sys.exit('%s is missing. Get the whole repository from %s, or give this script a file with your own candles.' % (path, REPO))
    out = {pair: {} for pair in START}
    with open(path, encoding='utf-8') as file:
        for row in csv.DictReader(file):
            for pair in START:
                if name == 'fed':
                    rate = float(row[pair] or 0)
                else:  # per euro, turned into dollar rates
                    usd, other = float(row['USD']), float(row[pair.replace('USD', '')] if pair != 'EURUSD' else 1)
                    rate = other / usd if pair.startswith('USD') else usd / other
                if rate:
                    out[pair][row['date']] = rate
    return out


def bank_charts(rates):
    charts = []
    for pair, days in rates.items():
        days = [d for d in sorted(days) if d >= START[pair]]
        only = ('sweep',) if pair in ('USDSEK', 'USDNOK') else None
        charts.append(Chart(pair, days, [rates[pair][d] for d in days], only))
    pairs = []
    for one, other in PAIRS:
        days = [d for d in sorted(set(rates[one]) & set(rates[other])) if d >= max(START[one], START[other])]
        pairs.append(tuple(Chart(pair, days, [rates[pair][d] for d in days]) for pair in (one, other)))
    return charts, pairs


def bank_groups(rates):
    """Turtle Soup and Quarterly Theory: {row: [(group, right?)]}. They use all rates since 1974, with a few weeks before that to warm up."""
    out = {}

    def add(row, group, right):
        if right is not None:
            out.setdefault(row, []).append((group, right))

    for pair, series in rates.items():
        chart = Chart(pair, sorted(series), [series[d] for d in sorted(series)])
        days, p = [date.fromisoformat(d) for d in chart.times], chart.path[3]
        _, H, L, C = chart.candles(chart.path)
        mondays = [days[i] - timedelta(days=days[i].weekday()) for i in chart.first]
        for name, h, l, c, dates, plus_one, ahead in (('', H, L, C, mondays, False, (1, 4)), ('plus one ', p, p, p, days, True, (1, 5))):
            for t, up in turtle_soup(h, l, c, plus_one):
                for x in ahead:
                    if t + x < len(c) and c[t + x] != c[t] and dates[t].year >= 1974:
                        d = dates[t]
                        group = d if plus_one and x == 1 else (d.year, d.month) if x == 4 else d.isocalendar()[:2]
                        add(('turtle', '%s%d' % (name, x) if name else x), group, (c[t + x] > c[t]) == up)
        for row, group, right in quarterly(dict(zip(days, (series[d] for d in chart.times)))):
            add(('quarterly', row), group, right)
    return out


# --- your own candles ------------------------------------------------------------------------------------------------

DAY_OR_MONTH = re.compile(r'(\d{1,2})[./-](\d{1,2})[./-](\d{4})(.*)', re.S)
YEAR_FIRST = re.compile(r'(\d{4})[./-](\d{1,2})[./-](\d{1,2})(.*)', re.S)
HOUR = re.compile(r'([ T]) *(\d{1,2})(:.*?) ?([AaPp]?)[Mm]?$', re.S)
THOUSANDS = re.compile(r'\d{1,3}(,\d{3})+(\.\d+)?$')
NAMES = {'price': 'close', 'close/last': 'close', 'zuletzt': 'close', 'eröffn.': 'open', 'hoch': 'high', 'tief': 'low', 'datum': 'date',  # investing.com, Nasdaq
         '开盘': 'open', '开盘价': 'open', '最高': 'high', '最高价': 'high', '最低': 'low', '最低价': 'low', '收盘': 'close', '收盘价': 'close',
         '日期': 'date', '时间': 'time', '交易日期': 'date'}  # AkShare and other Chinese sources


def clock_time(text):
    """3:00 and 3:00:00 PM, as Excel writes them, with two digits for the hour"""
    found = HOUR.match(text)
    if not found:
        return text
    between, hour, rest, half = found.groups()
    return '%s%02d%s' % (between, int(hour) % 12 + 12 * (half in 'Pp') if half else int(hour), rest)


def read_time(text, day_first=True):
    """A date, or seconds, milliseconds or microseconds since 1970 (negative before that). UTC unless the text names another time zone."""
    text = re.sub(r' GMT([+-]\d\d)(\d\d)$', r'\1:\2', text.strip())  # Dukascopy, local time
    local = DAY_OR_MONTH.match(text)
    if local:  # 24.12.2026 or 12/24/2026
        one, two, year, rest = local.groups()
        text = '%s-%02d-%02d%s' % ((year, int(two), int(one), rest) if day_first else (year, int(one), int(two), rest))
    local = YEAR_FIRST.match(text)
    if local:  # 2026/1/5
        year, month, day, rest = local.groups()
        text = '%s-%02d-%02d%s' % (year, int(month), int(day), rest)
    if len(text) == 8 and text.isdigit() and text[:2] in ('19', '20') and text[6:] != '00':
        text = '-'.join((text[:4], text[4:6], text[6:]))
    try:
        number = float(text)
    except ValueError:
        text = text.replace('Z', '+00:00')
    else:
        while abs(number) > 1e11:
            number /= 1000
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=number)
    when = datetime.fromisoformat(text[:10] + clock_time(text[10:]))
    return when.replace(tzinfo=FILE_TIME) if when.tzinfo is None else when.astimezone(timezone.utc)


def read_candles(path):
    """[(time, open, high, low, close)], oldest first, and the number of rows that make no candle"""
    with open(path, 'rb') as file:
        raw = file.read()
    try:
        text = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
    except UnicodeDecodeError:
        text = raw.decode('gb18030', 'replace')  # Excel in China
        text = text if '收盘' in text[:500] else raw.decode('cp1252', 'replace')
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        sys.exit('%s is empty.' % path)
    separator = max('\t;,', key=lines[0].count)
    rows = list(csv.reader(lines, delimiter=separator))
    head = [cell.strip().strip('<>').lower() for cell in rows[0]]
    if 'close' not in head:
        head = [NAMES.get(name, name) for name in head]
    if all(name in head for name in ('open', 'high', 'low', 'close')):
        when = [head.index(name) for name in ('date', 'time') if name in head]
        when = when or [i for i, name in enumerate(head) if 'time' in name or 'date' in name][:1] or [0]
        places, rows = [head.index(name) for name in ('open', 'high', 'low', 'close')], rows[1:]
    else:  # no names: date, perhaps a time, then open, high, low, close
        when = [0, 1] if len(rows[0]) > 1 and ':' in rows[0][1] else [0]
        places = range(len(when), len(when) + 4)
    # 05/06/2026 is May in the United States and June elsewhere, 3,630 is a price of 3.63 or of 3630: the whole file decides
    days = [m for m in (DAY_OR_MONTH.match(row[when[0]].strip()) for row in rows if len(row) > when[0]) if m]
    day_first = not any(int(m.group(2)) > 12 for m in days) and (any(int(m.group(1)) > 12 for m in days) or not any('/' in m.group(0)[:3] for m in days))
    commas = [row[i].strip().lstrip('$') for row in rows for i in places if i < len(row) and ',' in row[i]]
    decimal_comma = any(not THOUSANDS.match(x) for x in commas) or separator != ',' and not any('.' in x for x in commas)

    def price(cell):
        cell = cell.strip().lstrip('$')
        return float(cell.replace('.', '').replace(',', '.') if decimal_comma and ',' in cell else cell.replace(',', ''))

    utc = any(word in head[i] for i in when for word in ('gmt', 'utc'))  # Dukascopy names the time zone at the top of the column
    found, bad, first = {}, 0, ''
    for row in rows:
        try:
            t = read_time(' '.join(row[i].strip() for i in when), day_first)
            t = t.replace(tzinfo=timezone.utc) if utc else t
            o, h, l, c = (price(row[i]) for i in places)
            if not 0 < l <= min(o, c) <= max(o, c) <= h < float('inf'):
                raise ValueError
            found[t] = (o, h, l, c)
        except (ValueError, IndexError, OverflowError):
            bad, first = bad + 1, first or separator.join(row)
    if len(found) < 300:
        sys.exit('%s: %d candles could be read and %d rows could not; at least 300 candles are needed.\n'
                 'Expected: a time column and open, high, low, close, as TradingView and MetaTrader export them. First line: %s' % (path, len(found), bad, lines[0][:120]))
    if bad > 0.05 * (bad + len(found)):
        sys.exit('%s: %d of %d rows could not be read, and without them every result would be wrong. The first of these rows: %s' % (
            path, bad, bad + len(found), first[:120]))
    return [(t,) + found[t] for t in sorted(found)], bad


def chart_of(name, candles):
    return Chart(name, [x[0] for x in candles], tuple(list(side) for side in list(zip(*candles))[1:]))


def own_charts(paths, clock=None):
    """The charts, SMT pairs made of the candles that two files share, and what the reader should know about them"""
    charts, notes, files = [], [], []
    for path in paths:
        candles, bad = read_candles(path)
        name = os.path.splitext(os.path.basename(path))[0]
        gaps = sorted((b[0] - a[0]).total_seconds() for a, b in zip(candles, candles[1:]))
        minutes, zoned = gaps[len(gaps) // 2] / 60, candles[0][0].tzinfo is not FILE_TIME
        if clock and not zoned and minutes < 1380:
            candles = [(t,) + x for t, x in sorted({to_utc(clock, x[0]): x[1:] for x in candles}.items())]
        if minutes >= 1380:  # exchanges stamp the same day with different hours, some with the evening before
            candles = [(day,) + x for day, x in {(x[0] + timedelta(hours=3)).replace(hour=0, minute=0, second=0): x[1:] for x in candles}.items()]
        files.append((name, candles))
        charts.append(chart_of(name, candles))
        size, word = next((round(minutes / m), word) for m, word in ((40320, 'month'), (10080, 'week'), (1440, 'day'), (60, 'hour'), (0.01, 'minute')) if minutes >= m)
        if word == 'minute':
            size = round(minutes, 2)
        note = '%s: %s candles of %g %s%s, %s to %s' % (name, format(len(candles), ','), size, word, 's' * (size > 1), candles[0][0].date(), candles[-1][0].date())
        notes.append(note + (', %d unreadable rows left out' % bad if bad else ''))
        notes += open_killzones(charts[-1], minutes, zoned, clock)
        c = charts[-1].path[3]
        drift = (c[-1] - c[0]) / sqrt(sum(x[3] ** 2 for x in charts[-1].shape))
        if abs(drift) > 1.5:
            notes.append('  It %s %.0f%% in that time. That helps %s setups and hurts %s ones, and the coin-flip markets have no such trend.\n'
                         '  Compare the last two columns. A strong trend also leaves more fair value gaps open, so fewer are filled than on luck.' % (('rose', 100 * c[-1] / c[0] - 100, 'bullish', 'bearish') if drift > 0 else ('fell', 100 - 100 * c[-1] / c[0], 'bearish', 'bullish')))
    ready = [chart for chart in charts if chart.moves]
    if len(ready) == 2:  # count both at the same hours
        shared = {pair: [move for move in hours if move in ready[1].moves[pair]] for pair, hours in ready[0].moves.items()}
        for chart in ready:
            chart.count_windows(shared)
    pairs = []
    if len(files) == 1:
        notes.append('SMT divergence needs a second file with a market that usually moves together with this one.')
    else:
        (one, a), (other, b) = files
        shared = {x[0] for x in a} & {x[0] for x in b}
        if len(shared) < 300:
            notes.append('SMT divergence left out: the two files share %d candle times. Export the same candle size and time zone.' % len(shared))
        else:
            a, b = ([x for x in candles if x[0] in shared] for candles in (a, b))
            x, y = ([s[3] for s in chart_of('', candles).shape] for candles in (a, b))
            together = sum(map(mul, x, y)) / sqrt(sum(map(mul, x, x)) * sum(map(mul, y, y)) or 1)
            if together < 0:  # EUR/USD and the dollar index: turn the second one upside down
                top = max(x[2] for x in b) + min(x[3] for x in b)
                b = [(t, top - o, top - l, top - h, top - c) for t, o, h, l, c in b]
            pairs.append((chart_of(one, a), chart_of(other, b)))
            notes.append('SMT divergence: %s shared candles, their moves correlate %.2f%s' % (format(len(shared), ','), together, ', so %s is read upside down' % other if together < 0 else ''))
    return charts, pairs, notes


# --- the table -------------------------------------------------------------------------------------------------------

MAIN = [
    (('order block', 'all'), 'Order block holds'),
    (('fvg', 'filled'), 'Fair value gap fills'),
    (('fvg', 'holds'), 'Fair value gap holds'),
    (('sweep', 4), 'Liquidity sweep reverses'),
    (('breaker', 'breaker'), 'Breaker block turns price away'),
    (('breaker', 'mitigation'), 'Mitigation block turns price away'),
    (('ote', '62%'), 'OTE pullback resumes the move'),
    (('smt', 10), 'SMT divergence reverses'),
    (('strong weak', 'first'), 'Weak high or low breaks first'),
    (('turtle', 1), 'Turtle Soup reverses'),
    (('quarterly', 'week'), 'Quarterly Theory: Q3 reverses Q2'),
]
PICTURE = {  # longer names for the picture, which is often seen without any text around it
    ('order block', 'all'): 'Order block: new high before a break',
    ('fvg', 'filled'): 'Fair value gap: filled within 52 {w}',
    ('fvg', 'holds'): 'Fair value gap: new high before it breaks',
    ('sweep', 4): 'Sweep: price turned 4 {w} later',
    ('ote', '62%'): 'OTE: new high after a 62% pullback',
    ('smt', 10): 'SMT: turned 10 {d} after confirmation',
    ('strong weak', 'first'): 'Weak high breaks before strong low',
    ('turtle', 1): 'Turtle Soup: turned 1 {w1} later',
    ('quarterly', 'week'): 'Quarterly Theory: Wed against Tue',
}
BELOW = 'Nine dollar rates, one a day, no intraday candles, %s to %s. Source: %s. Calculations by FibAlgo.'
DETAILS = [
    ('Order block: price comes back to it, then makes a new high (low) before it goes through the block', 'order block', [
        ('returned', 'price came back to the block within 52 {w}'), ('all', 'the block held'), ('broke structure', '  the move had passed the last swing high'),
        ('did not', '  it had not'), ('difference', '  difference, points'), ('body', 'body of the candle only'), ('swings of 3', 'swings with 3 candles on each side'),
        ('half the time', 'half the time limit')]),
    ('Fair value gap: three candles leave a gap, price comes back and fills it', 'fvg', [
        ('returned', 'price came back to the gap within 52 {w}'), ('half', 'filled to the middle within 52 {w}'), ('filled', 'filled completely within 52 {w}'),
        ('filled 1', '  within 1 {w1}'), ('filled 4', '  within 4 {w}'), ('filled 13', '  within 13 {w}'), ('filled, half the time', '  within 26 {w}'),
        ('filled, big', '  big gaps, at least half the middle candle'), ('filled, closed', '  only if the middle candle closed past the first one'),
        ('holds', 'the gap held: a new high (low) before price went through it'), ('holds, half the time', '  half the time limit'),
        ('holds, big', '  big gaps, at least half the middle candle'), ('holds, closed', '  only if the middle candle closed past the first one')]),
    ('Liquidity sweep: price passes a swing high (low) and closes back', 'sweep', [
        ('share', 'first passes that closed back = sweeps'), (1, 'on the reversal side 1 {w1} later'), (2, 'on the reversal side 2 {w} later'), (4, 'on the reversal side 4 {w} later'),
        (8, 'on the reversal side 8 {w} later'), (12, 'on the reversal side 12 {w} later'), ('through 4', 'the level was closed through within 4 {w}'),
        ('through 12', 'the level was closed through within 12 {w}'), ('target 1', 'target reached before the stop, 1 to 1'), ('target 2', 'target reached before the stop, 2 to 1'),
        ('break', 'closed past the level instead: further out 4 {w} later')]),
    ('Breaker and mitigation block: a failed order block, price comes back to it and turns away', 'breaker', [
        ('returned', 'price came back to the failed block within 52 {w}'), ('both', 'turned away'), ('breaker', '  breaker block'), ('mitigation', '  mitigation block'),
        ('difference', '  difference, points')]),
    ('Optimal trade entry: a pullback into the leg, then a new high (low) before the leg is lost', 'ote', [
        ('62%', 'pullback to 62%'), ('70.5%', 'pullback to 70.5%'), ('79%', 'pullback to 79%'), ('inside', 'pullback to 62% that turned before 79%')]),
    ('SMT divergence: one market makes a new swing high (low), the other does not', 'smt', [
        ('share', 'new highs and lows that the other market did not make'), (1, 'on the reversal side 1 {d1} later'), (5, 'on the reversal side 5 {d} later'),
        (10, 'on the reversal side 10 {d} later'), (20, 'on the reversal side 20 {d} later'), (40, 'on the reversal side 40 {d} later'),
        ('both', 'both markets made it: reversal side 10 {d} later'), ('caught up', 'the other market made it after all within 20 {d}'),
        ('hindsight', 'counted from the high itself, 10 {d} later (hindsight)')]),
    ('Strong and weak highs and lows: price passes the weak line first', 'strong weak', [
        ('first', 'all cases'), ('near strong', '  price stood near the strong line'), ('halfway', '  about halfway'), ('near weak', '  near the weak line')]),
    ('Turtle Soup: a new 20-{c} high (low) fails', 'turtle', [
        (1, 'same candle, on the reversal side 1 {w1} later'), (4, 'same candle, on the reversal side 4 {w} later'),
        ('plus one 1', 'Plus One on daily rates, 1 day later'), ('plus one 5', 'Plus One on daily rates, 5 days later')]),
    ('Quarterly Theory: the third quarter moves against the second', 'quarterly', [
        ('week', 'week: Wednesday against Tuesday'), ('month', 'month: third week against second'), ('year', 'year: July to September against April to June')]),
]


class Results:
    def __init__(self, cases, coins, groups=None):
        self.real, self.coins, self.groups = shares(cases), coins, groups or {}
        self.cases = cases

    def row(self, row):
        """(cases, percent right, low, high, bullish percent, bearish percent) or None"""
        if row in self.groups:
            rows = self.groups[row]
            return (len(rows), 100 * sum(right for _, right in rows) / len(rows)) + group_spread(rows) + (None, None)
        luck = [one[row] for one in self.coins if row in one]
        if row not in self.real or not luck:
            return None
        sides = [[right for name, up, _, right in self.cases if name == row and right is not None and up == side] for side in (True, False)]
        n = sum(map(len, sides))
        return (n, self.real[row]) + spread(luck) + tuple(100 * sum(side) / len(side) if side else None for side in sides)

    def lucky(self, rows):
        """In how many percent of the coin-flip markets does at least one of these rows leave its range?"""
        ranges = {row: spread([one[row] for one in self.coins if row in one]) for row in rows if row not in self.groups and row in self.real}
        out = sum(any(row in one and not low <= one[row] <= high for row, (low, high) in ranges.items()) for one in self.coins)
        return len(ranges), 100 * out / max(1, len(self.coins))


def verdict(n, real, low, high):
    return 'too few cases' if 0 < n < 30 else 'inside' if low <= real <= high else 'ABOVE' if real > high else 'BELOW'


def line(label, r, own, width):
    n, real, low, high = r[:4]
    text = '%-*s %7s %6.1f%%  %5.1f%% to %4.1f%%  %-13s' % (width, label, format(n, ',') if n else '', real, low, high, verdict(n, real, low, high))
    if own:
        text += ''.join(' %6.1f%%' % x if x is not None else '       -' for x in r[4:6])
    return text.rstrip()


def report(results, own, details):
    """Print the tables. Gives the main rows for the picture."""
    unit = dict.fromkeys(('w', 'd'), 'candles') if own else {'w': 'weeks', 'd': 'days'}
    unit.update({'w1': unit['w'][:-1], 'd1': unit['d'][:-1], 'c': 'candle' if own else 'week'})
    main = [(row, label, results.row(row)) for row, label in MAIN]
    main = [x for x in main if x[2]]
    width = 62 if details else max([len(label) for _, label, _ in main] or [0])
    print(('\n%-*s %7s %7s  %-15s  %-13s' % (width, '', 'cases', 'real', 'coin-flip range', '') + (' bullish bearish' if own else '')).rstrip())
    for _, label, r in main:
        print(line(label, r, own, width))
    if details:
        for title, concept, rows in DETAILS:
            found = [(label.format(**unit), results.row((concept, name))) for name, label in rows]
            if any(r for _, r in found):
                print('\n' + title.format(**unit))
                for label, r in found:
                    if r:
                        print(line('  ' + label, r, own, width))
    return [(PICTURE.get(row, label).format(**unit), r) for row, label, r in main]


def killzone_table(results, charts, details):
    """The killzones, next to the coin flips and next to the same windows at other hours of the day"""
    moves = next((chart.moves for chart in charts if chart.moves), {})
    found = {(pair, move): results.row(('killzone', (pair, move))) for pair, hours in moves.items() for move in hours}
    if not any(found.get((pair, 0)) for pair in moves):
        return
    print('\nKillzones on a New York clock: %s.\nA window sweeps only the high or only the low of the window before it. Is its last close back inside?\n' % ', '.join(
        '%s %02d:00 to %02d:00' % (name, start, (start + length) % 24) for name, (start, length) in WINDOWS.items()))
    print('%-22s %7s %7s  %-15s  %-13s %7s %7s  %s' % ('', 'cases', 'real', 'coin-flip range', '', 'high', 'low', 'the same windows at other hours'))
    for pair in moves:
        r = found[pair, 0]
        if r:
            others = [found[pair, move][1] for move in moves[pair] if move and found[pair, move] and found[pair, move][0] >= 30]
            print('%-77s' % line('%s sweeps %s' % pair[::-1], r[:4] + (r[5], r[4]), True, 22) + (
                '  %.1f%% to %.1f%%, higher at %d of %d' % (min(others), max(others), sum(x > r[1] for x in others), len(others)) if others else '  too few cases'))
    print('\nhigh, low: the result after a sweep of the high, and of the low. Other hours: both windows moved by 1 to 23 hours, the lowest and the\n'
          'highest result. Hours in which your market is closed are left out.')
    for pair in moves if details else ():
        print('\n%s after %s' % pair[::-1])
        for name, label in (('one side', 'days with a sweep of only the high or only the low'), ('both sides', 'days with a sweep of both')):
            r = results.row(('killzone', (pair, name)))
            if r:
                print(line('  ' + label, r, False, 62))
        for move in moves[pair]:
            if found[pair, move]:
                print(line('  closed back inside, %s from %02d:00, %s from %02d:00%s' % (
                    pair[0], (WINDOWS[pair[0]][0] + move) % 24, pair[1], (WINDOWS[pair[1]][0] + move) % 24, '' if move else ' *'), found[pair, move], False, 62))
    if details:
        print('\n* the killzones themselves; the lines below them are the same windows, moved')


def picture(main, title, blue, below):
    """The main table as an SVG"""
    low, high = 10 * floor(min(min(r[1], r[2]) for _, r in main) / 10), 10 * ceil(max(max(r[1], r[3]) for _, r in main) / 10)
    left, right, height = 305, 600, 31 * len(main)

    def at(value):
        return left + (value - low) / (high - low) * (right - left)

    def text(x, y, words, colour='#ededed', weight=500, anchor='start', size=14.5):
        words = words.replace('&', '&amp;').replace('<', '&lt;')
        return "<text x='%.1f' y='%.1f' fill='%s' font-weight='%d' text-anchor='%s' font-size='%s'>%s</text>" % (x, y, colour, weight, anchor, size, words)

    out = ["<svg xmlns='http://www.w3.org/2000/svg' role='img' font-family='Inter, Arial, Helvetica, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif'"
           " viewBox='-24 -24 908 %d' width='908' height='%d'><title>%s</title>" % (height + 160, height + 160, title.replace('&', '&amp;').replace('<', '&lt;')),
           "<rect x='-24' y='-24' width='908' height='%d' rx='14.4' fill='#121316'/>" % (height + 160), text(0, 8, title, weight=700, size=17),
           text(860, 8, 'Compare each blue dot with its own grey bar, not with 50%', anchor='end', size=13)]
    for value in range(low, high + 1, 10):
        out.append(text(at(value), 42, '%d%%' % value, '#bcbec5', anchor='middle'))
        out.append("<path d='M%.1f 52V%d' stroke='#24262c'/>" % (at(value), 54 + height))
    out += [text(x, 42, words, '#bcbec5', anchor='end') for x, words in ((665, 'Cases'), (735, 'Real'), (860, 'Pure luck'))]
    for i, (label, r) in enumerate(main):
        n, real, a, b = r[:4]
        y = 54 + 31 * i
        colour = '#5fb7e6' if a <= real <= b else '#ffb259'
        out += ["<path d='M0 %dH860' stroke='#2c2e35'/>" % y, text(0, y + 20.5, label, weight=600),
                "<rect x='%.1f' y='%.1f' width='%.1f' height='14' rx='7' fill='#4b4f5a'/>" % (at(a), y + 8.5, max(3, at(b) - at(a))),
                "<circle cx='%.1f' cy='%.1f' r='6' fill='%s' stroke='#121316' stroke-width='1.6'/>" % (at(real), y + 15.5, colour),
                text(665, y + 20.5, format(n, ','), anchor='end'), text(735, y + 20.5, '%.1f%%' % real, weight=600, anchor='end'),
                text(860, y + 20.5, '%.1f–%.1f%%' % (a, b), '#bcbec5', anchor='end')]
    y = 54 + height
    out += ["<path d='M0 %dH860' stroke='#2c2e35'/>" % y, "<circle cx='6' cy='%d' r='6' fill='#5fb7e6'/>" % (y + 22), text(18, y + 27, blue, '#bcbec5', size=13),
            "<rect x='160' y='%d' width='34' height='14' rx='7' fill='#4b4f5a'/>" % (y + 15), text(202, y + 27, 'what pure luck gives, 95 times out of 100', '#bcbec5', size=13),
            text(0, y + 50, below, '#8d919b', size=12.5), text(0, y + 68, REPO, '#8d919b', size=12.5), '</svg>']
    return ''.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description='Do smart money concepts beat a coin flip?', epilog='Rules, results and limits: https://' + REPO)
    parser.add_argument('files', nargs='*', help='one or two CSV files with your own candles; without any, the central bank rates are used')
    parser.add_argument('--details', action='store_true', help='print every row')
    parser.add_argument('--coins', type=int, default=1000, help='number of coin-flip markets (1000)')
    parser.add_argument('--data', choices=sorted(BANKS), default='fed', help='central bank rates to use without a file (fed)')
    parser.add_argument('--svg', help='also draw the main table into this file')
    parser.add_argument('--tz', type=read_clock, metavar='NY+7', help='the clock of a file that names no time zone, for the killzones: NY+7, LONDON+2, UTC+3')
    parser.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1), help='processes that work side by side')
    q = parser.parse_args()
    if len(q.files) > 2:
        parser.error('give one file, or two for SMT divergence')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    own, groups = bool(q.files), None
    if own:
        charts, pairs, notes = own_charts(q.files, q.tz)
        below = '%s, %s to %s' % (' and '.join(chart.name for chart in charts), charts[0].times[0].date(), charts[0].times[-1].date())
    else:
        rates = bank_rates(q.data)
        charts, pairs = bank_charts(rates)
        groups = bank_groups(rates)
        days = [d for chart in charts for d in (chart.times[0], chart.times[-1])]
        notes = ['%s: nine dollar rates, one a day, %s to %s. Weekly candles, except SMT and strong/weak (daily).' % (BANKS[q.data][1], min(days), max(days))]
        below = BELOW % (min(days), max(days), BANKS[q.data][1])
    print('\n'.join(notes))
    prepare(charts, pairs, q.details)
    cases = market()
    compared, changed = look_ahead(charts, pairs)
    print('Look-ahead check: charts cut off at five points and counted again, %s cases compared, %s.' % (
        format(compared, ','), '%d CHANGED. A rule uses later candles, so its number means nothing' % changed if changed else 'none changed'))
    results = Results(cases, flip(charts, pairs, q.details, q.coins, max(1, q.workers)), groups)
    print('%s coin-flip markets: the same moves, a coin decides the direction of each.%s' % (
        format(q.coins, ','), ' So few of them give a rough range, 1,000 is better.' if q.coins < 200 else ''))
    main_rows = report(results, own, q.details)
    if not main_rows:
        sys.exit('No cases found.')
    killzone_table(results, charts, q.details)
    rows, lucky = results.lucky([row for row, _ in MAIN])
    print('\ninside: can\'t be told apart from chance. ABOVE or BELOW: chance alone puts a row there about once in 20 times;\n'
          'in %.0f%% of the coin-flip markets at least one of these %d rows was outside. Only compare a number with the range in its own row.' % (lucky, rows))
    print('No spreads, no fees, no advice. Rules: https://' + REPO)
    if q.svg:
        with open(q.svg, 'w', encoding='utf-8') as file:
            file.write(picture(main_rows, 'Smart money concepts vs a coin flip', 'your chart' if own else 'real exchange rates', below))
        print('Picture: ' + q.svg)


if __name__ == '__main__':
    main()
