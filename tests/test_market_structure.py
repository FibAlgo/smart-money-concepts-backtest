"""market_structure.py: breaks drawn by hand, a slow second count that walks candle by candle, and no look at later candles."""
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import market_structure as ms
from smc_backtest import bank_charts, bank_rates


def slow_layer(H, L, C, n):
    """One structure the way Pine Script runs it: one candle at a time, with a flag for a level that is already broken"""
    high = low = None
    high_broken = low_broken = True
    trend, out = 0, {}
    for t in range(len(C)):
        i = t - n
        if i >= n:
            others = [x for x in range(i - n, t + 1) if x != i]
            if all(H[i] > H[x] for x in others):
                high, high_broken = i, False
            if all(L[i] < L[x] for x in others):
                low, low_broken = i, False
        if not high_broken and C[t] > H[high]:
            out[t] = (high, True, trend == -1, H[high])
            trend, high_broken = 1, True
        elif not low_broken and C[t] < L[low]:
            out[t] = (low, False, trend == 1, L[low])
            trend, low_broken = -1, True
    return out


def slow_breaks(H, L, C):
    small, large = slow_layer(H, L, C, 5), slow_layer(H, L, C, 15)
    out = [(t, p, up, 'MSS' if turn else 'larger BOS') for t, (p, up, turn, _) in large.items()]
    out += [(t, p, up, 'CHoCH' if turn else 'BOS') for t, (p, up, turn, level) in small.items() if t not in large or large[t][3] != level]
    return sorted(out)


def slow_race(chart, path):
    """The main question on daily rates, with every day after the week looked at in turn"""
    _, H, L, C = chart.candles(path)
    rates, out = path[3], []
    for t, p, up, kind in slow_breaks(H, L, C):
        sign = 1 if up else -1
        start = min(sign * x for w in range(p + 1, t + 1) for x in (H[w], L[w]))
        goal, last, result = 2 * sign * C[t] - start, chart.clock[chart.after[t] - 1], None
        for day in range(chart.after[t], len(rates)):
            if chart.clock[day] - last > 364:
                break
            if sign * rates[day] >= goal or sign * rates[day] <= start:
                result = sign * rates[day] >= goal
                break
        out.append((kind, up, chart.after[t], result))
    return out


def charts(bank):
    return [chart for chart in bank_charts(bank_rates(bank))[0] if not chart.concepts]


def coin_path(chart, seed):
    rng = random.Random(seed)
    return chart.coin([rng.choice((1.0, -1.0)) for _ in chart.shape])


def test_by_hand():
    p = [1, 2, 3, 4, 5, 10, 9, 8, 7, 6, 5, 6, 7, 11, 12, 17, 16, 12, 8, 4]
    # 10 is a swing high, known five candles later at 5, broken by the close at 11. 5 is a swing low, broken by the close at 4
    assert ms.breaks(p, p, p) == [(13, 5, True, 'BOS'), (19, 10, False, 'CHoCH')]
    q = [-x for x in p]
    assert ms.breaks(q, q, q) == [(13, 5, False, 'BOS'), (19, 10, True, 'CHoCH')]
    after, clock = range(1, len(p) + 1), range(len(p))
    first = ms.count((p, p, p, p), (p, p, p, p), after, clock, 52)[0]
    assert first == (ms.RACE, 'BOS', True, 14, True)  # the move came from 5 to 11, so the target is 17: touched
    p[15] = 16.9
    assert ms.count((p, p, p, p), (p, p, p, p), after, clock, 52)[0][4] is False  # now 5 is touched first, or passed
    assert ms.first_touch([3, 9], [2, 1], 0, 2, True, 9, 1) is None  # both in one candle


def test_slow_count():
    compared = 0
    for seed, chart in enumerate(charts('ecb')):
        for path in (chart.path, coin_path(chart, seed), coin_path(chart, 100 + seed)):
            _, H, L, C = chart.candles(path)
            assert ms.breaks(H, L, C) == slow_breaks(H, L, C)
            fast = [case[2:] for case in ms.follow(chart, path) if case[1] == ms.RACE]
            assert fast == slow_race(chart, path)
            compared += len(fast)
    assert compared > 1500


def test_no_later_candles():
    """Charts cut off early: what was known by then does not change"""
    for chart in charts('ecb'):
        whole = ms.follow(chart, chart.path)
        for part in (0.3, 0.55, 0.8):
            end = chart.after[int(len(chart.after) * part)]
            short = chart.cut(end)
            early = [case for case in ms.follow(short, short.path) if case[4] < end]
            then = [case for case in whole if case[4] < end]
            assert Counter(case[:5] for case in early) == Counter(case[:5] for case in then)
            assert not Counter(case for case in early if case[5] is not None) - Counter(then)


def test_published_numbers():
    """The counts in the README and in results/market_structure.txt: went on, back, open"""
    wanted = {'fed': {'all': (491, 363, 173), 'before 1999': (197, 122, 56), 'since 1999': (294, 241, 117), 'BOS': (207, 150, 26), 'CHoCH': (166, 136, 43),
                      'larger BOS': (70, 40, 46), 'MSS': (48, 37, 58)},
              'ecb': {'all': (293, 255, 118), 'BOS': (127, 106, 17), 'CHoCH': (105, 93, 35), 'larger BOS': (32, 34, 30), 'MSS': (29, 22, 36)}}
    for bank, rows in wanted.items():
        cases = [case for chart in charts(bank) for case in ms.follow(chart, chart.path) if case[1] == ms.RACE]
        for row, numbers in rows.items():
            n = Counter(case[5] for case in cases if row in ('all', case[0], case[2]))
            assert (n[True], n[False], n[None]) == numbers, (bank, row, n)


if __name__ == '__main__':
    for name, test in list(globals().items()):
        if name.startswith('test_'):
            test()
            print('ok', name)
