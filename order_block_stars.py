#!/usr/bin/env python3
"""Do 4 and 5 star order blocks hold more often? The stars of our own TradingView indicator, next to a coin flip.

    python order_block_stars.py                 the Federal Reserve's dollar rates since 1974, weekly candles
    python order_block_stars.py --data ecb      the European Central Bank's rates since 1999

FibAlgo's ICT Order Blocks draws a block, scores it from 0 to 100 percent and shows the score as 1 to 5 stars. Its page used to tell
readers to focus on 4 and 5 stars, which is 60 percent and more. This script draws the same blocks at the default settings, waits
until the score is final (one candle after the block appears), and then asks: price comes back to the block for the first time.
Does it make a new high before it falls through the block? (Bearish blocks: a new low before it rises through.)

The rule and what would count as a result were written down before the first count. There is no volume in these rates, so the
volume part of the score is always 0. That caps a block without a fair value gap at 59 percent: here, 4 and 5 stars mean
that the strong candle left a gap.
"""
import argparse
import os
import random
import sys
from bisect import bisect_right
from collections import Counter
from math import exp
from multiprocessing import Pool
from operator import itemgetter, neg

from smc_backtest import BANKS, SEED, bank_charts, bank_rates, spread

LOOKBACK, ATR_PERIOD, MAX_BLOCKS = 10, 14, 10  # the indicator's default settings; a strong candle has a body above 1 ATR
WEIGHT, GAP, BODY, VOLUME = 30, 25, 20, 10     # what each part of the score can add at most
HIGH = 60                                      # 4 stars start here
FIVE, FOUR = '5 stars', '4 stars'
NAMES = {'new high': 'new high before price is below the block', 'near': '1 ATR away before a weekly close beyond the block',
         'full': 'whole candle as the block, new high'}


def average_range(H, L, C, n=ATR_PERIOD):
    """Wilder's average true range, as ta.atr() in Pine Script"""
    out, last = [None] * len(C), None
    true = [H[0] - L[0]] + [max(h, c) - min(l, c) for h, l, c in zip(H[1:], L[1:], C)]
    for i in range(n - 1, len(C)):
        last = sum(true[:n]) / n if last is None else (last * (n - 1) + true[i]) / n
        out[i] = last
    return out


def score(body, size, average, gap):
    """0 to 100. The volume part is in the total but can add nothing, because these rates come without volume."""
    points = min(WEIGHT / 2 * body / average, WEIGHT) + (GAP if gap else 0) + BODY * min(body / size, 1)
    return int(100 * points / (WEIGHT + GAP + BODY + VOLUME) + 0.5)


def indicator(O, H, L, C, full=False):
    """Every order block the indicator draws: [bullish?, its candle, the strong candle, lower edge, upper edge, ATR, score, gone].

    gone: the candle at whose close it stops being an order block on the chart. Price closed through it, or ten newer zones pushed it out.
    The score needs the candle after the strong one, so a strong last candle is left out.
    """
    n, average, out, zones, used = len(C), average_range(H, L, C), [], [], set()
    for t in range(n - 1):
        kept = []
        for bullish, breaker, block in zones:
            if C[t] < block[3] if bullish else C[t] > block[4]:
                if breaker:
                    continue  # closed through a second time: deleted
                block[7] = t  # a broken order block turns into a breaker block, which keeps its place among the ten
                bullish, breaker = not bullish, True
            kept.append((bullish, breaker, block))
        zones, body, up = kept, abs(C[t] - O[t]), C[t] > O[t]
        if average[t] and body > average[t]:
            j = next((j for j in range(t - 1, max(-1, t - 1 - LOOKBACK), -1) if (C[j] <= O[j] if up else C[j] >= O[j])), None)
            if j is not None and j not in used:
                low, high = (L[j], H[j]) if full or O[j] == C[j] else sorted((O[j], C[j]))
                if C[t] > high if up else C[t] < low:
                    used.add(j)
                    gap = L[t + 1] > H[t - 1] if up else H[t + 1] < L[t - 1]
                    block = [up, j, t, low, high, average[t], score(body, H[t] - L[t], average[t], gap), n]
                    out.append(block)
                    zones.append((up, False, block))
        for _, breaker, block in zones[:-MAX_BLOCKS]:
            if not breaker:
                block[7] = t
        zones = zones[-MAX_BLOCKS:]
    return out


def race(p, clock, r, top, low, wait=364):
    """True: price is above the last high first. False: below the block first. None: neither within a year."""
    for i in range(r, bisect_right(clock, clock[r] + wait)):
        if p[i] > top or p[i] < low:
            return p[i] > top
    return None


def near_race(p, clock, r, goal, low, closes, wait=364):
    """True: price reaches the goal before a candle closes below the block."""
    for i in range(r, bisect_right(clock, clock[r] + wait)):
        if p[i] >= goal:
            return True
        if i in closes and p[i] < low:
            return False
    return None


def count(chart, prices, closes, full=False):
    """[(block, day on which price comes back, new high first?, 1 ATR first?)]. Instead of the day: 'early' if price was back
    before the score was final, None if it did not come back while the block was on the chart."""
    first, after, clock, out = chart.first, chart.after, chart.clock, []
    O, H, L, C = chart.candles((None, None, None, prices))
    down = list(map(neg, prices))
    for block in indicator(O, H, L, C, full):
        up, j, t, low, high, average, _, gone = block
        p, low, high, week = (prices, low, high, L[t + 1]) if up else (down, -high, -low, -H[t + 1])
        if week <= high:
            out.append((block, 'early', None, None))
            continue
        r = next((i for i in range(after[t + 1], after[gone] if gone < len(C) else len(p)) if p[i] <= high), None)
        if r is None:
            out.append((block, None, None, None))
            continue
        out.append((block, r, race(p, clock, r, max(p[first[j + 1]:r]), low), near_race(p, clock, r, high + average, low, closes)))
    return out


def shares(cases, whole):
    """{(rule, group): [held, broken]}. The groups are True (4 and 5 stars) and False, and for the first rule also 5 and 4 stars alone."""
    out = {(rule, group): [0, 0] for rule in NAMES for group in (True, False, FIVE, FOUR)}
    for rule, found, place in (('new high', cases, 2), ('near', cases, 3), ('full', whole, 2)):
        for case in found:
            if case[place] is not None:
                points = case[0][6]
                out[rule, points >= HIGH][not case[place]] += 1
                if points >= HIGH:
                    out[rule, FIVE if points >= 80 else FOUR][not case[place]] += 1
    return out


def percent(held, broken):
    return 100 * held / (held + broken) if held + broken else None


WORLD = None


def prepare(charts):
    global WORLD
    calendar = sorted({t for chart in charts for t in chart.times})
    place = {t: i for i, t in enumerate(calendar)}
    WORLD = [(chart, itemgetter(*[place[t] for t in chart.times[1:]]), {a - 1 for a in chart.after}) for chart in charts], len(calendar)


def market(number=None):
    """(cases, cases with the whole candle as the block) of the real market, or of coin-flip market `number`: the same daily moves,
    one coin per day decides the direction for all rates together"""
    charts, days = WORLD
    coin = None if number is None else random.Random(SEED + number).choices((1.0, -1.0), k=days)
    cases, whole = [], []
    for chart, turn, closes in charts:
        prices = chart.prices if coin is None else list(map(exp, chart.coin(turn(coin))[3]))
        cases += count(chart, prices, closes)
        whole += count(chart, prices, closes, full=True)
    return cases, whole


def coin_shares(number):
    return shares(*market(number))


def main():
    parser = argparse.ArgumentParser(description='Do 4 and 5 star order blocks hold more often?')
    parser.add_argument('--data', choices=sorted(BANKS), default='fed')
    parser.add_argument('--coins', type=int, default=1000)
    parser.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1))
    q = parser.parse_args()
    charts = [chart for chart in bank_charts(bank_rates(q.data))[0] if not chart.concepts]
    prepare(charts)
    cases, whole = market()
    real = shares(cases, whole)
    with Pool(q.workers, prepare, (charts,)) as pool:
        coins = pool.map(coin_shares, range(q.coins), 5)
    print('%s: %d dollar rates, one a day, %s to %s, weekly candles' % (
        BANKS[q.data][1], len(charts), min(chart.times[0] for chart in charts), max(chart.times[-1] for chart in charts)))
    print('\n%-16s %6s %8s %9s %6s %7s %5s' % ('Order blocks', 'drawn', 'too soon', 'no return', 'held', 'broken', 'open'))
    groups = [('4 and 5 stars', lambda s: s >= HIGH), ('1 to 3 stars', lambda s: s < HIGH)]
    for name, test in groups + [('  %d stars' % n, lambda s, n=n: min(s // 20 + 1, 5) == n) for n in (5, 4, 3, 2, 1)]:
        found = [case for case in cases if test(case[0][6])]
        back = Counter(case[2] for case in found if isinstance(case[1], int))
        if found:
            print('%-16s %6d %8d %9d %6d %7d %5d' % (name, len(found), sum(case[1] == 'early' for case in found), sum(case[1] is None for case in found),
                                                  back[True], back[False], back[None]))
    print('too soon: price was back before the score was final. no return: not while the block was on the chart. open: undecided after a year.')
    print('\n%d coin-flip markets\n%-52s %6s %7s   %-16s %s' % (q.coins, '', 'cases', 'real', 'coin-flip range', 'middle'))
    for rule, words in NAMES.items():
        print(words)
        luck = []
        for high, name in ((True, '4 and 5 stars'), (False, '1 to 3 stars')):
            luck.append([percent(*one[rule, high]) for one in coins])
            print('  %-50s %6d %6.1f%%   %5.1f%% to %5.1f%% %6.1f%%' % ((name, sum(real[rule, high]), percent(*real[rule, high])) + spread(luck[-1]) + (sorted(luck[-1])[len(coins) // 2],)))
        gaps = [a - b for a, b in zip(*luck)]
        a, b = spread(gaps)
        gap = percent(*real[rule, True]) - percent(*real[rule, False])
        print('  %-50s %6s %+6.1f    %+5.1f  to %+5.1f  %+6.1f   %s' % ('difference, points', '', gap, a, b, sorted(gaps)[len(gaps) // 2], 'inside' if a <= gap <= b else 'ABOVE' if gap > b else 'BELOW'))
    print('for information only: 5 stars and 4 stars alone, %s' % NAMES['new high'])
    for group in (FIVE, FOUR):
        luck = [percent(*one['new high', group]) for one in coins]
        print('  %-50s %6d %6.1f%%   %5.1f%% to %5.1f%% %6.1f%%' % ((group, sum(real['new high', group]), percent(*real['new high', group])) + spread(luck) + (sorted(luck)[len(coins) // 2],)))
    print('\ninside: can\'t be told apart from chance. Weekly candles of exchange rates without volume: says nothing about gold, stocks or a 5-minute chart.')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
