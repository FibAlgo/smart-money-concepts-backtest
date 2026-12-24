#!/usr/bin/env python3
"""Which currency pairs show SMT divergence, how often, and what happened next?

    python smt_pairs.py               every pair that moves together, on the Federal Reserve's dollar rates
    python smt_pairs.py --data ecb    the same pairs on the European Central Bank's rates since 1999
    python smt_pairs.py --days 1      where price is one day later instead of ten (also 5, 20 and 40)
    python smt_pairs.py --coins 200   fewer coin-flip markets: quicker, but a rougher range

Nine currencies against the dollar make 36 pairs. A pair is counted if its daily moves correlate 0.5 or more on the Federal Reserve's
rates since both currencies float. That was decided before anything was counted. Two rates that move in opposite directions, like
EUR/USD and USD/CHF, are counted too: one of them is read upside down, so a high in one is compared with a low in the other.

The rule is smt_divergence() in smc_backtest.py. A coin-flip market has the same daily moves, but a coin decides the direction of each
day, one coin for all currencies together. They still move together, only the order of ups and downs is luck.
"""
import argparse
import os
import random
import sys
from itertools import combinations
from math import sqrt
from multiprocessing import Pool
from operator import itemgetter

import smc_backtest as smc

LEAST = 0.5  # correlation of the daily moves
RATES = ('EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD', 'USDJPY', 'USDCHF', 'USDCAD', 'USDSEK', 'USDNOK')
DAYS = 10
WORLD = None


def correlation(x, y):
    a, b = sum(x) / len(x), sum(y) / len(y)
    return sum((p - a) * (q - b) for p, q in zip(x, y)) / sqrt(sum((p - a) ** 2 for p in x) * sum((q - b) ** 2 for q in y))


def two_charts(rates, one, other, turned=False):
    """Both rates on the days on which both exist, since both currencies float"""
    days = [d for d in sorted(set(rates[one]) & set(rates[other])) if d >= max(smc.START[one], smc.START[other])]
    return (smc.Chart(one, days, [rates[one][d] for d in days]),
            smc.Chart(other, days, [1 / rates[other][d] if turned else rates[other][d] for d in days]))


def choose(rates):
    """[(correlation, one, other)] of all pairs, the closest first, and how many of them move together"""
    out = []
    for one, other in combinations(RATES, 2):
        a, b = two_charts(rates, one, other)
        out.append((correlation(a.shape, b.shape), one, other))
    out.sort(key=lambda x: -abs(x[0]))
    return out, sum(abs(x[0]) >= LEAST for x in out)


def count(pair, paths):
    """[new highs and lows, how many of them the other market did not make, cases with a known end, right after DAYS days]"""
    out = [0, 0, 0, 0]
    for (_, row), _, _, right in smc.follow_pair(pair, paths):
        if row == 'share':
            out[0] += 1
            out[1] += right
        elif row == DAYS and right is not None:
            out[2] += 1
            out[3] += right
    return out


def prepare(pairs, days):
    global WORLD, DAYS
    DAYS = days
    calendar = sorted({d for a, _ in pairs for d in a.times})
    place = {d: i for i, d in enumerate(calendar)}
    WORLD = pairs, [itemgetter(*[place[d] for d in a.times[1:]]) for a, _ in pairs], len(calendar)


def coin_market(number):
    pairs, turn, days = WORLD
    coin = random.Random(smc.SEED + number).choices((1.0, -1.0), k=days)
    return [count(pair, [chart.coin(pick(coin)) for chart in pair]) for pair, pick in zip(pairs, turn)]


def percent(rows):
    n = sum(r[2] for r in rows)
    return 100 * sum(r[3] for r in rows) / n if n else None


def name(one, other, turned):
    def slash(pair):
        return pair[:3] + '/' + pair[3:]
    return '%s + %s%s' % (slash(one), slash(other), ' upside down' if turned else '')


def main():
    global DAYS
    parser = argparse.ArgumentParser(description='SMT divergence, pair by pair')
    parser.add_argument('--data', choices=sorted(smc.BANKS), default='fed')
    parser.add_argument('--days', type=int, choices=(1, 5, 10, 20, 40), default=10, help='days after the swing is known (10)')
    parser.add_argument('--coins', type=int, default=1000)
    parser.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1))
    q = parser.parse_args()
    DAYS = q.days
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    ranked, enough = choose(smc.bank_rates('fed'))
    main_table = {frozenset(p) for p in smc.PAIRS}
    below = [x for x in ranked[enough:] if frozenset(x[1:]) in main_table]  # in the main table, but not close enough for this one
    chosen, rates = ranked[:enough] + below, smc.bank_rates(q.data)
    pairs = [two_charts(rates, one, other, cor < 0) for cor, one, other in chosen]
    real = [count(pair, [chart.path for chart in pair]) for pair in pairs]
    with Pool(q.workers, prepare, (pairs, DAYS)) as pool:
        coins = pool.map(coin_market, range(q.coins), 4)

    print('%s, up to %s. %d of 36 pairs move together (correlation of the daily moves %.1f or more).' % (
        smc.BANKS[q.data][1], max(a.times[-1] for a, _ in pairs), enough, LEAST))
    print('%s coin-flip markets: the same moves, one coin a day for all currencies together.\n' % format(q.coins, ','))
    print('%-34s %5s %11s  %9s %6s %6s  %8s  %s' % ('', 'since', 'correlation', 'new highs', 'SMT', 'share', 'reversal', 'coin-flip range'))
    print('%-34s %5s %11s  %9s %6s %6s  %8s' % ('', '', '', 'and lows', 'cases', '', '%d day%s' % (DAYS, 's' * (DAYS > 1))))
    outside, ranges = 0, []
    for i, (cor, one, other) in enumerate(chosen):
        a = pairs[i][0]
        low, high = smc.spread([percent([c[i]]) for c in coins])
        ranges.append((low, high))
        n, smt, known, _ = real[i]
        value = percent([real[i]])
        if i < enough:
            outside += not low <= value <= high
        elif i == enough:
            print('\nBelow %.1f, but in the main table of smc_backtest.py:' % LEAST)
        print('%-34s %5s %11.2f  %9s %6s %5.1f%%  %7.1f%%  %4.1f%% to %4.1f%%  %s' % (
            name(one, other, cor < 0), a.times[0][:4], abs(correlation(a.shape, pairs[i][1].shape)), format(n, ','), format(known, ','), 100 * smt / n, value, low, high,
            smc.verdict(known, value, low, high)))
    new = [i for i in range(enough) if frozenset(chosen[i][1:]) not in main_table]
    print()
    for words, which in (('All %d pairs that move together' % enough, range(enough)), ('Only the %d that are not in the main table' % len(new), new)):
        rows = [real[i] for i in which]
        low, high = smc.spread([percent([c[i] for i in which]) for c in coins])
        n, smt, known = (sum(r[x] for r in rows) for x in range(3))
        print('%-42s %21s %6s %5.1f%%  %7.1f%%  %4.1f%% to %4.1f%%  %s' % (
            words, format(n, ','), format(known, ','), 100 * smt / n, percent(rows), low, high, smc.verdict(known, percent(rows), low, high)))
    luck = [sum(not low <= percent([row]) <= high for row, (low, high) in zip(c[:enough], ranges)) for c in coins]
    print('\nPairs outside their own range: %d of %d. In a coin-flip market %.1f on average, and at least one in %.0f%% of them.' % (
        outside, enough, sum(luck) / len(luck), 100 * sum(x > 0 for x in luck) / len(luck)))
    print('Pairs share currencies, so their cases are not independent of each other. The coin-flip range knows that, the number of cases does not.')
    print('Reversal: %d day%s after the swing is known, both markets are on the reversal side (half, if only one is). No spreads, no fees, no advice.' % (
        DAYS, 's' * (DAYS > 1)))


if __name__ == '__main__':
    main()
