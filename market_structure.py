#!/usr/bin/env python3
"""After a break of structure (BOS) or a change of character (CHoCH, MSS), does price go on? Next to a coin flip.

    python market_structure.py                 the Federal Reserve's dollar rates since 1974, weekly candles
    python market_structure.py --data ecb      the European Central Bank's rates since 1999
    python market_structure.py chart.csv       your own candles, exported from TradingView or MetaTrader 5

The breaks are those of FibAlgo's ICT Market Structure at its default settings. A swing high is higher than the 5 candles before it
and the 5 after it (15 for the larger structure), so it is known only 5 (or 15) candles later. A candle that closes above the last
one breaks it. In a rising or new structure that is a BOS, in a falling one a CHoCH (5 candles) or an MSS (15 candles).

The question: the low of the move that broke the high is as far below the close as the target is above it. Which one does price
touch first? Luck alone gives about 50 percent. Breaks downward are the same upside down.

The rule and what would count as a result were written down before the first count. Two things were added afterwards: the split at
1999, when the euro began and the second set of rates starts, and the candles without a break. There the way price went over the last
10 candles takes the place of the break, and their low (high) is the start of the move. If they go on as often, it isn't the break.
"""
import argparse
import os
import random
import sys
from bisect import bisect_right
from collections import Counter
from multiprocessing import Pool
from operator import itemgetter

from smc_backtest import BANKS, SEED, bank_charts, bank_rates, own_charts, spread

SMALL, LARGE = 5, 15  # Swing Length, and three times as many candles for the larger structure
KINDS = ('BOS', 'CHoCH', 'larger BOS', 'MSS')
ERAS = ('before 1999', 'since 1999')
RACE, QUIET, EXTREME, LATER, DAILY = 'race', 'no break', 'new high', 'later', 'daily'


def structure(H, L, C, n):
    """Every break: (candle that closes beyond the swing, candle of the swing, upward?, against the trend?)"""
    top = bottom = None  # the swings that can still be broken
    trend = 0
    for t in range(2 * n, len(C)):
        i = t - n  # a swing at candle i is known now, not earlier
        x = H[i]
        if x > H[i - 1] and x > H[i + 1] and x > max(H[i - n:i]) and x > max(H[i + 1:t + 1]):
            top = i
        x = L[i]
        if x < L[i - 1] and x < L[i + 1] and x < min(L[i - n:i]) and x < min(L[i + 1:t + 1]):
            bottom = i
        if top is not None and C[t] > H[top]:
            yield t, top, True, trend == -1
            top, trend = None, 1
        elif bottom is not None and C[t] < L[bottom]:
            yield t, bottom, False, trend == 1
            bottom, trend = None, -1


def breaks(H, L, C):
    """Both structures together: (candle, swing, upward?, kind). The small one is left out where both break the same price at once."""
    large = {t: (p, up, turn) for t, p, up, turn in structure(H, L, C, LARGE)}
    out = [(t, p, up, KINDS[2 + turn]) for t, (p, up, turn) in large.items()]
    for t, p, up, turn in structure(H, L, C, SMALL):
        side = H if up else L
        if t not in large or large[t][1] != up or side[large[t][0]] != side[p]:
            out.append((t, p, up, KINDS[turn]))
    return sorted(out)


def first_touch(h, l, start, end, up, goal, stop, strict=False):
    """True: price reaches the goal first. False: the stop. None: neither in time, or both in the same candle."""
    for i in range(start, end):
        if up:
            on, back = (h[i] > goal, l[i] < stop) if strict else (h[i] >= goal, l[i] <= stop)
        else:
            on, back = (l[i] < goal, h[i] > stop) if strict else (l[i] <= goal, h[i] >= stop)
        if on or back:
            return None if on and back else on
    return None


def count(path, candles, after, clock, wait, extras=True):
    """[(rule, kind, upward?, step after the break, result)]. The result is True, False, 0.5 for an unchanged price, or None."""
    _, h, l, _ = path
    _, H, L, C = candles
    out = []
    for t, p, up, kind in breaks(H, L, C):
        low, high, start = min(L[p + 1:t + 1]), max(H[p + 1:t + 1]), after[t]
        end = bisect_right(clock, clock[start - 1] + wait)
        stop, extreme = (low, high) if up else (high, low)
        out.append((RACE, kind, up, start, first_touch(h, l, start, end, up, 2 * C[t] - stop, stop)))
        if extras:
            out.append((EXTREME, kind, up, start, first_touch(h, l, start, end, up, extreme, stop, strict=True)))
            move = C[t + 4] - C[t] if t + 4 < len(C) else None
            out.append((LATER, kind, up, start, None if move is None else 0.5 if move == 0 else (move > 0) == up))
    return out


def quiet(path, candles, after, clock, wait, back=10):
    """The same race from every candle on which nothing broke, in the direction of the last 10 candles"""
    _, h, l, _ = path
    _, H, L, C = candles
    out, broken = [], {case[0] for case in breaks(H, L, C)}
    for t in range(2 * LARGE, len(C)):
        if t in broken or C[t] == C[t - back]:
            continue
        up, start = C[t] > C[t - back], after[t]
        stop = min(L[t - back + 1:t + 1]) if up else max(H[t - back + 1:t + 1])
        if stop != C[t]:
            end = bisect_right(clock, clock[start - 1] + wait)
            out.append((QUIET, QUIET, up, start, first_touch(h, l, start, end, up, 2 * C[t] - stop, stop)))
    return out


def follow(chart, path):
    """Every case of one chart. In front of it: the years it belongs to, None for a file of your own"""
    candles = chart.candles(path)
    out = count(path, candles, chart.after, chart.clock, chart.wait) + quiet(path, candles, chart.after, chart.clock, chart.wait)
    if chart.flat:  # the same rule with every daily rate as a candle of its own
        steps = range(1, len(path[3]) + 1)
        out += [(DAILY,) + case[1:] for case in count(path, path, steps, chart.clock, chart.wait, extras=False)]
    return [(ERAS[chart.times[case[3] - 1] >= '1999'] if chart.flat else None,) + case for case in out]


def shares(cases):
    """{(rule, kind or years): percent that went on}. The kind 'all' holds every break."""
    found = {}
    for era, rule, kind, _, _, result in cases:
        if result is not None:
            for key in ((rule, 'all'), (rule, kind), (rule, era)):
                one = found.setdefault(key, [0, 0])
                one[0] += 1
                one[1] += result
    return {key: 100 * on / n for key, (n, on) in found.items()}


WORLD = None


def prepare(charts):
    global WORLD
    calendar = sorted({t for chart in charts for t in chart.times})
    place = {t: i for i, t in enumerate(calendar)}
    WORLD = [(chart, itemgetter(*[place[t] for t in chart.times[1:]])) for chart in charts], len(calendar)


def market(number=None):
    """All cases of the real market, or of coin-flip market `number`: the same moves, one coin per day decides the direction for all charts"""
    charts, days = WORLD
    coin = None if number is None else random.Random(SEED + number).choices((1.0, -1.0), k=days)
    return [case for chart, turn in charts for case in follow(chart, chart.path if coin is None else chart.coin(turn(coin)))]


def coin_shares(number):
    return shares(market(number))


def main():
    parser = argparse.ArgumentParser(description='After a BOS, CHoCH or MSS, does price go on?')
    parser.add_argument('file', nargs='?', help='a CSV file with your own candles; without it, the central bank rates are used')
    parser.add_argument('--data', choices=sorted(BANKS), default='fed')
    parser.add_argument('--coins', type=int, default=1000)
    parser.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1))
    q = parser.parse_args()
    if q.file:
        charts, _, notes = own_charts([q.file])
        print(notes[0])
        if any('in that time' in note for note in notes):
            print('Price mostly went one way in this file, and the coin-flip markets have no trend. So more breaks go on than on luck even if there is\n'
                  'nothing to find: on 240 random charts that rose about 14-fold in 3,000 candles, the first row was ABOVE on 19% (without a trend: 4%).')
    else:
        charts = [chart for chart in bank_charts(bank_rates(q.data))[0] if not chart.concepts]
        print('%s: %d dollar rates, one a day, %s to %s, weekly candles' % (
            BANKS[q.data][1], len(charts), min(chart.times[0] for chart in charts), max(chart.times[-1] for chart in charts)))
    prepare(charts)
    cases = market()
    real = shares(cases)
    with Pool(q.workers, prepare, (charts,)) as pool:
        coins = pool.map(coin_shares, range(q.coins), 5)
    eras = ERAS if q.data == 'fed' and not q.file else ()
    unit = 'candles' if q.file else 'weeks'
    tables = [('Went on as far as the move had come, before price was back at its start', (RACE, QUIET)),
              ('Made a new high (low) before price was past the start of the move. The start is often further away, so luck is high too', (EXTREME,)),
              ('Further in the direction of the break 4 %s later' % unit, (LATER,)),
              ('The first question again, with every daily rate as a candle of its own', () if q.file else (DAILY,))]
    for title, rules in tables:
        if not rules:
            continue
        print('\n%s\n%-28s %6s %8s %6s %5s %7s   %-16s %7s' % (title, '', 'cases', 'went on', 'back', 'open', 'real', 'coin-flip range', 'middle'))
        rows = []
        for rule in rules:
            name = '%s without a break' % unit if rule == QUIET else 'every break'
            rows += [(rule, 'all', name)] + [(rule, kind, '  ' + kind) for kind in KINDS if rule != QUIET] + [(rule, era, '  ' + era) for era in eras]
        for rule, kind, name in rows:
            n = Counter(case[5] for case in cases if case[1] == rule and kind in ('all', case[2], case[0]))
            luck = sorted(one[rule, kind] for one in coins if (rule, kind) in one)
            if (rule, kind) in real and luck:
                low, high = spread(luck)
                x = real[rule, kind]
                print('%-28s %6d %8d %6d %5d %6.1f%%   %5.1f%% to %5.1f%% %6.1f%%   %s' % (
                    name, sum(n.values()), n[True], n[False], n[None] + n[0.5], x, low, high, luck[len(luck) // 2], 'inside' if low <= x <= high else 'ABOVE' if x > high else 'BELOW'))
    ranges = {kind: spread([one[RACE, kind] for one in coins if (RACE, kind) in one]) for kind in KINDS if (RACE, kind) in real}
    out = sum(any((RACE, kind) in one and not low <= one[RACE, kind] <= high for kind, (low, high) in ranges.items()) for one in coins)
    print('\nopen: neither within a year%s, or unchanged. In %.0f%% of the coin-flip markets at least one of the four kinds is outside its own range.' % (
        ' (52 candles), or both in one candle' if q.file else '', 100 * out / max(1, len(coins))))
    print('inside: can\'t be told apart from chance. No spreads, no fees, no advice.')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
