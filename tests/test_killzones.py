"""Checks the killzones: the clocks, nights drawn by hand, our TradingView indicator step by step, and the same candles in files with
different time zones. Loads nothing, needs nothing: python tests/test_killzones.py"""
import os
import random
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from math import exp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import smc_backtest as smc

ASIA, NEW_YORK = smc.SESSIONS
HOUR = timedelta(hours=1)


def utc(*day):
    return datetime(*day, tzinfo=timezone.utc)


def opening_times(start, end, minutes=15, market='forex'):
    """When candles open, in UTC. Forex: Sunday 17:00 to Friday 17:00 in New York. Gold: the same without 17:00 to 18:00. Crypto: always."""
    out = []
    while start < end:
        shown = smc.on_clock('NY', start)
        if market == 'crypto' or (shown + 7 * HOUR).weekday() < 5 and not (market == 'gold' and shown.hour == 17):
            out.append(start)
        start += timedelta(minutes=minutes)
    return out


def random_candles(times, seed, size=0.0004, step=0.01):
    rnd, price, out = random.Random(seed), 2000.0, []
    for t in times:
        walk = [price]
        for _ in range(4):
            walk.append(walk[-1] * exp(rnd.gauss(0, size * (2 if 7 <= t.hour < 20 else 1))))
        out.append((t,) + tuple(round(round(x / step) * step, 2) for x in (walk[0], max(walk), min(walk), walk[-1])))
        price = out[-1][-1]
    return out


def ready(candles, moves=None):
    chart = smc.chart_of('made up', candles)
    chart.concepts = ('killzone',)  # leaves out what the other test counts
    chart.count_windows(moves or {pair: [0] for pair in smc.SESSIONS})
    return chart


def count(chart, signs=None):
    return smc.killzones(chart, chart.coin(signs) if signs else chart.path)


def record(cases, pair):
    """What the table of the indicator shows: nights, one side, both sides, closed back inside after one side"""
    rows = {name: [right for row, _, _, right in cases if row == (pair, name)] for name in ('one side', 'both sides', 0)}
    assert len(rows[0]) == sum(rows['one side'])
    return len(rows['one side']), sum(rows['one side']), sum(rows['both sides']), sum(rows[0])


# 1. The clocks

assert [x.isoformat(' ') for x in smc.summer('NY', 2026)] == ['2026-03-08 07:00:00', '2026-11-01 06:00:00']
assert [x.isoformat(' ') for x in smc.summer('LONDON', 2026)] == ['2026-03-29 01:00:00', '2026-10-25 01:00:00']
assert [x.date().isoformat() for x in smc.summer('NY', 2006)] == ['2006-04-02', '2006-10-29']
compared = 0
try:
    from zoneinfo import ZoneInfo
    ZONES = {'NY': ZoneInfo('America/New_York'), 'LONDON': ZoneInfo('Europe/London')}
except Exception:  # Python 3.8, or no time zone data on this computer
    ZONES = {}
for city, zone in ZONES.items():
    for i in range(24 * 365 * 31):
        t = utc(2000, 1, 1) + i * HOUR
        assert smc.on_clock(city, t) == t.astimezone(zone).replace(tzinfo=None), (city, t)
        compared += 1
for text in ('NY+7', 'LONDON+2', 'UTC+3', 'UTC-5:30', 'NY', 'gmt', 'America/New_York'):
    clock = smc.read_clock(text)
    wrong = [t for t in (utc(2026, 1, 1) + i * HOUR for i in range(8760)) if smc.to_utc(clock, smc.on_clock(clock[0], t) + clock[1]) != t]
    assert len(wrong) == (clock[0] in ('NY', 'LONDON')), (text, wrong)  # only the hour that a clock shows twice in autumn
for text in ('EST', 'NY7', '+3', 'UTC+3:75'):
    try:
        smc.read_clock(text)
    except smc.argparse.ArgumentTypeError:
        continue
    raise AssertionError(text)
print('Clocks: %s' % ('%s hours since 2000 as in the time zone database' % format(compared, ',') if compared else 'no time zone database here, only the known days checked'))


# 2. Nights drawn by hand. Asia moves from 99 to 101. London, with its highest, lowest and last price:

LONDON = {'high, back inside': (102, 100, 100.5), 'high, back to the line': (102, 100, 101), 'high, stays out': (102, 100, 101.5), 'low, back inside': (100, 98, 99.5),
          'low, stays out': (100, 98, 98.5), 'both': (102, 98, 100), 'only touches the high': (101, 100, 100), 'quiet': (100.5, 99.5, 100)}


def drawn(times):
    """London does these eight things in turn. New York goes to 110 every second day and comes back."""
    out, night = [], -1
    for t in times:
        shown = smc.on_clock('NY', t)
        clock, o, h, l, c = shown.hour + shown.minute / 60, 100, 100, 100, 100
        if clock == 20:
            night += 1
        top, bottom, last = list(LONDON.values())[night % 8]
        if clock == 21:
            h, l = 101, 99
        elif clock == 3:
            h, l = top, bottom
        elif clock == 4.75:
            h, l, c = max(100, last), min(100, last), last
        elif clock == 8 and night % 2:
            h = 110
        out.append((t, o, h, l, c))
    return out


times = opening_times(utc(2026, 2, 22, 22), utc(2026, 4, 17, 21))  # eight weeks, 40 nights, clocks change in New York and in London
cases = count(ready(drawn(times)))
assert record(cases, ASIA) == (40, 25, 5, 15)
assert Counter((up, right) for row, up, _, right in cases if row == (ASIA, 0)) == {(False, 1): 10, (False, 0): 5, (True, 1): 5, (True, 0): 5}  # up: the low was swept
assert record(cases, NEW_YORK) == (40, 20, 0, 20)
assert record(count(ready(drawn(times)[13:])), ASIA) == (39, 24, 5, 14), 'half a window at the start of the file must not count'
print('Nights drawn by hand: every count as worked out')


# 3. The record of our open-source TradingView indicator, candle by candle as its Pine code keeps it (stepKz and stepRec)
# https://github.com/FibAlgo/free-tradingview-indicators/blob/main/indicators/ict-session-killzones-sweep-outcome-record.pine
# Left out here: on TradingView it also counts half a window at the first candle of the chart, and it looks one candle back, so the last
# window needs one candle more. After a gap of days in the data it can compare London with an older Asian range. This script does not.

def indicator(chart):
    _, high, low, close = chart.path
    hours = [smc.on_clock('NY', t).hour for t in chart.times]
    boxes = {name: {'seen': False, 'done': False} for name in smc.WINDOWS}
    records = {pair: {'armed': False, 'n': 0, 'one': 0, 'both': 0, 'back': 0} for pair in smc.SESSIONS}
    for i in range(1, len(hours)):
        state = {}
        for name, (start, length) in smc.WINDOWS.items():
            on, was = (hours[i] - start) % 24 < length, (hours[i - 1] - start) % 24 < length
            state[name] = on, on and not was, was and not on
        for name, (on, starts, ends) in state.items():
            k = boxes[name]
            if starts:
                k.update(seen=True, done=False, hi=high[i], lo=low[i])
            elif on and k['seen']:
                k.update(hi=max(k['hi'], high[i]), lo=min(k['lo'], low[i]))
            if ends and k['seen']:
                k.update(end=chart.times[i], done=True)
        for pair, r in records.items():
            ref, (on, starts, ends) = boxes[pair[0]], state[pair[1]]
            if starts:
                r.update(armed=ref['done'] and chart.times[i] - ref['end'] <= 12 * HOUR, rh=ref.get('hi'), rl=ref.get('lo'), sh=False, sl=False)
            if on and r['armed']:
                r.update(sh=r['sh'] or high[i] > r['rh'], sl=r['sl'] or low[i] < r['rl'], lc=close[i])
            if ends and r['armed']:
                r['n'] += 1
                if r['sh'] and r['sl']:
                    r['both'] += 1
                elif r['sh'] or r['sl']:
                    r['one'] += 1
                    r['back'] += r['sh'] and r['lc'] <= r['rh'] or r['sl'] and r['lc'] >= r['rl']
                r['armed'] = False
    return {pair: (r['n'], r['one'], r['both'], r['back']) for pair, r in records.items()}


nights = 0
for seed, (market, minutes) in enumerate([(market, minutes) for market in ('forex', 'gold', 'crypto') for minutes in (5, 15, 30, 60)]):
    rnd = random.Random(seed)
    times = opening_times(utc(2026, 1, 4, 22), utc(2026, 4, 24, 20) if minutes == 5 else utc(2026, 12, 4, 20), minutes, market)
    holidays = set(rnd.sample(range(330), 12))  # no candles from 17:00 to 17:00, and one candle in fifty is missing
    times = [t for t in times if (smc.on_clock('NY', t) + 7 * HOUR).timetuple().tm_yday not in holidays and rnd.random() > 0.02]
    chart = ready(random_candles(times, seed))
    cases, wanted = count(chart), indicator(chart)
    assert {pair: record(cases, pair) for pair in smc.SESSIONS} == wanted, (market, minutes, wanted)
    nights += sum(x[0] for x in wanted.values())
print('The indicator, step by step: the same record in %s pairs of windows' % format(nights, ','))


# 4. The same candles in files with different time zones, over more than a year

times = opening_times(utc(2025, 9, 14, 21), utc(2026, 11, 20, 22))
candles = random_candles(times, 1)


def write(path, form, head='time,open,high,low,close\n', separator=','):
    with open(path, 'w') as file:
        file.write(head + ''.join(separator.join([form(x[0])] + ['%.2f' % p for p in x[1:]]) + '\n' for x in candles))


def counted(path, clock=None):
    (chart,), _, notes = smc.own_charts([path], clock and smc.read_clock(clock))
    return [(row, up, chart.times[start], right) for row, up, start, right in count(chart)], '\n'.join(notes)


def new_york_iso(t):
    shown = smc.on_clock('NY', t)
    return shown.replace(tzinfo=timezone(shown - t.replace(tzinfo=None))).isoformat()


MT5 = '<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\n'
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, 'chart.csv')
    write(path, lambda t: '%d' % t.timestamp())
    wanted, notes = counted(path)
    assert len(wanted) > 10000 and 'start at 17:00 (61 times). Forex' in notes, notes
    assert counted(path, 'UTC+3')[0] == wanted and '--tz is not needed' in counted(path, 'UTC+3')[1]
    for form in (new_york_iso, lambda t: t.isoformat(), lambda t: t.strftime('%Y-%m-%dT%H:%M:%SZ')):
        write(path, form)
        assert counted(path)[0] == wanted
    write(path, lambda t: t.strftime('%d.%m.%Y %H:%M:%S.000'), 'Gmt time,Open,High,Low,Close\n')
    assert counted(path)[0] == wanted
    write(path, lambda t: (t - 5 * HOUR).strftime('%d.%m.%Y %H:%M:%S.000 GMT-0500'), 'Local time,Open,High,Low,Close\n')
    assert counted(path)[0] == wanted
    for clock in ('NY+7', 'LONDON+2', 'UTC+3', 'UTC', 'NY'):
        city, plus = smc.read_clock(clock)
        write(path, lambda t: (smc.on_clock(city, t) + plus).strftime('%Y.%m.%d\t%H:%M:%S'), MT5, '\t')
        assert counted(path, clock)[0] == wanted, clock
        cases, notes = counted(path)
        assert not cases and '--tz NY+7' in notes, 'a file that names no time zone must ask for it'
        if clock == 'NY+7':
            assert 'start at 00:00 (61 times). Forex' in notes, notes
            for wrong in ('LONDON+2', 'UTC+2'):  # right in winter, wrong for weeks or months: the count changes and the note shows it
                cases, notes = counted(path, wrong)
                assert cases != wanted and ' and ' in notes.split('start at ')[1].split('Forex')[0], notes
print('Files: TradingView in UTC and in New York time, Dukascopy in GMT and in local time and five MetaTrader clocks give the same %s cases' % format(len(wanted), ','))


# 5. Other hours: only those in which the market is open during both windows

CLOSED = {'forex': {ASIA: {13, 14, 18, 19, 20}, NEW_YORK: {8, 9, 13, 14}}, 'gold': {ASIA: {13, 14, 15, 18, 19, 20, 21}, NEW_YORK: {8, 9, 10, 13, 14, 15}}, 'crypto': {ASIA: set(), NEW_YORK: set()}}
for market, closed in CLOSED.items():
    found = smc.open_hours(opening_times(utc(2026, 1, 4, 22), utc(2026, 6, 5, 21), 15, market))
    assert {pair: set(range(24)) - set(hours) for pair, hours in found.items()} == closed, (market, found)


# 6. The coin: nothing to find in random markets, and a market in which London always comes back is noticed

def verdicts(candles):
    chart = ready(candles)
    smc.prepare([chart], [], False)
    results = smc.Results(smc.market(), [smc.coin_shares(i) for i in range(60)])
    return [smc.verdict(*results.row(('killzone', (pair, 0)))[:4]) for pair in smc.SESSIONS]


times = opening_times(utc(2026, 1, 4, 22), utc(2026, 5, 29, 21), 30)
flags = [x for seed in range(8) for x in verdicts(random_candles(times, seed))]
assert flags.count('inside') >= 13 and 'too few cases' not in flags, flags
back, asia = [], []
for t, o, h, l, c in random_candles(times, 9):
    shown = smc.on_clock('NY', t)
    if shown.hour >= 20:
        asia = asia + [h, l] if shown.hour > 20 or shown.minute else [h, l]
    if (shown.hour, shown.minute) == (4, 30):
        c = round((max(asia) + min(asia)) / 2, 2)
        h, l = max(h, c), min(l, c)
    back.append((t, o, h, l, c))
assert verdicts(back)[0] == 'ABOVE'
touched = 0
for seed in range(6):  # few price steps per candle: a window often touches the old high exactly, which is no sweep, with the coin neither
    chart = ready(random_candles(times, seed, step=2))
    _, h, l, _ = chart.path
    touched += sum(max(h[a:b]) == max(h[first:end]) for _, a, b, first, end in chart.nights)
    upside_down = [(name, up != (name[1] == 0), start, right) for name, up, start, right in count(chart, [-1] * (len(times) - 1))]
    assert upside_down == count(chart), 'turned around as a whole, the highs become the lows and nothing else changes'
assert touched > 50, touched
chart = ready(random_candles(times, 3), smc.open_hours(times))
compared, changed = smc.look_ahead([chart], [])
assert compared and not changed, 'the killzones look ahead'
print('The coin: %d of %d random rows outside their range, a market that always comes back is ABOVE, nothing looks ahead' % (len(flags) - flags.count('inside'), len(flags)))
print('All checks passed')
