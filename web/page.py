"""Runs smc_backtest.py in the reader's browser. The page calls the functions below; texts go in and come out as JSON.

A browser has no processes, so the page shares the coin-flip markets out among several workers. Everything else, every number and
every line of the table, comes from the same main() that runs on the command line.
"""
import io
import json
import os
import sys
from ast import literal_eval
from contextlib import redirect_stdout
from functools import lru_cache

sys.path.insert(0, '/')
os.makedirs('/charts', exist_ok=True)
os.chdir('/charts')
import smc_backtest as smc  # noqa: E402

NOW = {}
row_of = lru_cache(maxsize=None)(literal_eval)  # a row is a tuple, JSON has none: it travels as its repr


def load(text):
    """Read the files. Every worker does this once. The clock is what the reader has chosen for a file that names no time zone."""
    names, clock = json.loads(text)
    try:
        loaded = smc.own_charts(names, smc.read_clock(clock) if clock else None)
    except SystemExit as reason:
        return json.dumps({'error': str(reason)})
    smc.prepare(loaded[0], loaded[1], True)
    NOW.clear()
    NOW.update(names=names, clock=clock, loaded=loaded)
    return json.dumps({'notes': loaded[2]})


def count(_):
    """The real chart, and the look-ahead check"""
    NOW.update(cases=smc.market(), look=smc.look_ahead(*NOW['loaded'][:2]))
    return json.dumps({'look': NOW['look']})


def coins(text):
    """[{row: percent right}] of these coin-flip markets"""
    return json.dumps([{repr(row): share for row, share in smc.coin_shares(number).items()} for number in json.loads(text)])


def line(key, label, found):
    n, real, low, high, up, down = found
    return {'key': key, 'label': label, 'n': n, 'real': real, 'low': low, 'high': high, 'verdict': smc.verdict(n, real, low, high),
            'text': ['-' if x is None else '%.1f%%' % x for x in (real, low, high, up, down)]}


def killzones(results):
    """Both killzones, and what the same windows give at other hours of the day"""
    hours, out = next((chart.moves for chart in NOW['loaded'][0] if chart.moves), {}), []
    for pair, moves in hours.items():
        found = {move: results.row(('killzone', (pair, move))) for move in moves}
        if found[0]:
            others = [x[1] for move, x in found.items() if move and x and x[0] >= 30]
            out.append(dict(line('killzone|' + pair[1], '%s sweeps %s' % pair[::-1], found[0]), others=others and [
                '%.1f%%' % min(others), '%.1f%%' % max(others), sum(x > found[0][1] for x in others), len(others)]))
    return out


def as_many(results, markets):
    """In how many percent of the made-up markets do at least as many rows of the page leave their range as here?"""
    shown = [row for row, _ in smc.MAIN] + [('killzone', (pair, 0)) for pair in smc.SESSIONS]
    rows = {row: found for row, found in ((row, results.row(row)) for row in shown) if found and found[0] >= 30}

    def outside(shares):
        return sum(row in shares and not low <= shares[row] <= high for row, (_, _, low, high, _, _) in rows.items())

    here = outside(results.real)
    return 100 * sum(outside(one) >= here for one in markets) / len(markets)


def result(text):
    """The table, the picture and the whole text of the command line, for the coin-flip markets counted so far"""
    markets, seen = [{row_of(row): share for row, share in one.items()} for one in json.loads(text)], {}

    def report(results, own, details):
        seen['results'] = results
        return usual['report'](results, own, details)

    # What the workers have counted already isn't counted again.
    known = {'own_charts': lambda *_: NOW['loaded'], 'market': lambda number=None: NOW['cases'], 'look_ahead': lambda *_: NOW['look'],
             'flip': lambda *_: markets, 'report': report}
    usual = {name: getattr(smc, name) for name in known}
    command, printed = ['smc_backtest.py', '--details', '--coins', str(len(markets)), '--svg', 'picture.svg'], io.StringIO()
    try:
        vars(smc).update(known)
        sys.argv = command + (['--tz', NOW['clock']] if NOW['clock'] else []) + ['--'] + NOW['names']
        with redirect_stdout(printed):
            smc.main()
    except SystemExit as reason:
        return json.dumps({'error': str(reason)})
    finally:
        vars(smc).update(usual)
    results = seen['results']
    rows = [line('%s|%s' % row, label, found) for row, label, found in ((row, label, results.row(row)) for row, label in smc.MAIN) if found]
    with open('picture.svg', encoding='utf-8') as file:
        svg = file.read()
    text = '\n'.join(x for x in printed.getvalue().splitlines() if not x.startswith('Picture: ')).strip()
    return json.dumps({'rows': rows, 'killzones': killzones(results), 'as_many': as_many(results, markets), 'svg': svg, 'printed': text})
