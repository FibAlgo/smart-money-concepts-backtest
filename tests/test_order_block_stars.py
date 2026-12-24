"""order_block_stars.py: blocks drawn by hand, a slow second count that walks candle by candle, and no look at later candles."""
import os
import random
import sys
from math import exp

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import order_block_stars as stars
from smc_backtest import bank_charts, bank_rates


def slow(O, H, L, C):
    """The indicator the way Pine Script runs it: one candle at a time, a list of zones, the score one candle later."""
    zones, everything, average, total = [], [], None, 0
    for t in range(len(C)):
        true = H[t] - L[t] if t == 0 else max(H[t] - L[t], abs(H[t] - C[t - 1]), abs(L[t] - C[t - 1]))
        total += true
        average = None if t < 13 else total / 14 if t == 13 else average + (true - average) / 14
        for z in everything:  # the strong candle was the one before: its gap is known now
            if z['t'] == t - 1:
                gap = L[t] > H[t - 2] if z['up'] else H[t] < L[t - 2]
                z['score'] = int((z['points'] + 25 * gap) / 85 * 100 + 0.5)
        for z in list(zones):
            side = z['up'] != z['breaker']
            if (side and C[t] < z['low']) or (not side and C[t] > z['high']):
                if z['breaker']:
                    zones.remove(z)
                else:
                    z['breaker'], z['gone'] = True, t
        body = abs(C[t] - O[t])
        if average and body > average:
            up = C[t] > O[t]
            for j in range(t - 1, t - 11, -1):
                if j < 0:
                    break
                if (up and C[j] <= O[j]) or (not up and C[j] >= O[j]):
                    low, high = min(O[j], C[j]), max(O[j], C[j])
                    if low == high:
                        low, high = L[j], H[j]
                    if (C[t] > high if up else C[t] < low) and all(z['j'] != j for z in everything):
                        points = min(15 * body / average, 30) + 20 * body / (H[t] - L[t])
                        z = {'up': up, 'j': j, 't': t, 'low': low, 'high': high, 'points': points, 'breaker': False, 'gone': None, 'score': None}
                        zones.append(z)
                        everything.append(z)
                    break
        if len(zones) > 10:
            z = zones.pop(0)
            if not z['breaker']:
                z['gone'] = t
    return [(z['up'], z['j'], z['t'], z['low'], z['high'], z['score'], len(C) if z['gone'] is None else z['gone']) for z in everything if z['score'] is not None]


def slow_results(chart, prices):
    """The same cases, with every day looked at from the start"""
    week = {day: w for w, (a, b) in enumerate(zip(chart.first, chart.after)) for day in range(a, b)}
    O, H, L, C = chart.candles((None, None, None, prices))
    out = []
    for up, j, t, low, high, points, gone in slow(O, H, L, C):
        sign = 1 if up else -1
        near, far = (high, low) if up else (low, high)
        r = result = None
        for day in range(chart.after[t], len(prices)):
            x = prices[day]
            if r is None:
                if week.get(day, t) > gone:
                    break
                if sign * x <= sign * near:
                    if week.get(day) == t + 1:
                        r = 'early'
                        break
                    r = day
                    seen = prices[chart.first[j + 1]:day]
                    top = max(seen) if up else min(seen)
            if r is not None:
                if chart.clock[day] - chart.clock[r] > 364:
                    break
                if sign * x > sign * top or sign * x < sign * far:
                    result = sign * x > sign * top
                    break
        out.append((up, j, t, points, r, result))
    return out


def plain(cases):
    return [(b[0], b[1], b[2], b[6], r, held) for b, r, held, _ in cases]


def coin_prices(chart, seed):
    rng = random.Random(seed)
    return list(map(exp, chart.coin([rng.choice((1.0, -1.0)) for _ in chart.shape])[3]))


def test_by_hand():
    O, H, L, C = [10.0] * 20, [10.5] * 20, [9.5] * 20, [10.2] * 20
    C[17], (O[18], H[18], L[18], C[18]) = 9.8, (10.0, 13.0, 10.0, 13.0)  # a falling candle, then a strong rising one without wicks
    O[19], H[19], L[19], C[19] = 13.0, 13.5, 12.0, 13.2                  # the candle after it stays above the falling one: a gap
    (up, j, t, low, high, average, score, gone), = stars.indicator(O, H, L, C)
    assert (up, j, t, low, high, gone) == (True, 17, 18, 9.8, 10.0, 20)
    assert score == 88  # 2 ATR and more, a gap, no wicks: all but the volume part
    L[19] = 10.4  # no gap now
    assert stars.indicator(O, H, L, C)[0][6] == 59
    turned = [[-x for x in side] for side in (O, L, H, C)]
    assert stars.indicator(*turned)[0][:5] == [False, 17, 18, -10.0, -9.8]


def test_slow_count():
    charts = [c for c in bank_charts(bank_rates('ecb'))[0] if not c.concepts]
    compared = 0
    for seed, chart in enumerate(charts):
        for prices in (chart.prices, coin_prices(chart, seed), coin_prices(chart, 100 + seed)):
            closes = {a - 1 for a in chart.after}
            fast = plain(stars.count(chart, prices, closes))
            assert fast == slow_results(chart, prices)
            compared += len(fast)
    assert compared > 3000


def test_no_later_candles():
    """Charts cut off early: what was known by then does not change"""
    for chart in [c for c in bank_charts(bank_rates('ecb'))[0] if not c.concepts]:
        whole = plain(stars.count(chart, chart.prices, {a - 1 for a in chart.after}))
        for part in (0.3, 0.55, 0.8):
            end = chart.after[int(len(chart.after) * part)]
            cut = chart.cut(end)
            early = plain(stars.count(cut, cut.prices, {a - 1 for a in cut.after}))
            then = {case[:5]: case[5] for case in whole if isinstance(case[4], int) and case[4] < end}
            now = {case[:5]: case[5] for case in early if isinstance(case[4], int)}
            assert set(now) == set(then)
            assert all(now[key] is None or now[key] == then[key] for key in now)


def test_published_numbers():
    """The counts in the README and in results/order_block_stars.txt"""
    for bank, wanted in (('fed', ([200, 1317], [18, 100])), ('ecb', ([121, 786], [6, 64]))):
        cases = []
        for chart in [c for c in bank_charts(bank_rates(bank))[0] if not c.concepts]:
            cases += stars.count(chart, chart.prices, {a - 1 for a in chart.after})
        found = stars.shares(cases, [])
        assert (found['new high', True], found['new high', False]) == wanted, bank


if __name__ == '__main__':
    for name, test in list(globals().items()):
        if name.startswith('test_'):
            test()
            print('ok', name)
