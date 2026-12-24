"""Do the scripts still give the published numbers? Counts the real rates in data/, without coins. A few seconds: python tests/test_numbers.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import smc_backtest as smc
import smt_pairs

# row: (cases with a result, percent right), as in the README and in the articles it links to
PUBLISHED = {
    'fed': {('order block', 'all'): (2461, 30.4), ('order block', 'broke structure'): (1164, 22.9), ('order block', 'did not'): (1297, 37.2),
            ('fvg', 'returned'): (7998, 87.9), ('fvg', 'half'): (7998, 83.5), ('fvg', 'filled'): (7998, 79.2), ('fvg', 'filled 1'): (7998, 20.3),
            ('fvg', 'filled 4'): (7998, 44.1), ('fvg', 'filled 13'): (7998, 63.6), ('fvg', 'holds'): (7164, 24.3), ('fvg', 'filled, big'): (4760, 74.7),
            ('sweep', 'share'): (2084, 24.2), ('sweep', 1): (503, 48.5), ('sweep', 4): (502, 47.1), ('sweep', 12): (500, 44.8), ('sweep', 'through 4'): (502, 61.6),
            ('sweep', 'through 12'): (500, 77.6), ('sweep', 'target 1'): (503, 45.1), ('breaker', 'both'): (1916, 35.1), ('breaker', 'breaker'): (1017, 34.3),
            ('breaker', 'mitigation'): (899, 35.9), ('ote', '62%'): (2014, 32.6), ('ote', '70.5%'): (1887, 25.2), ('ote', '79%'): (1771, 19.0), ('ote', 'inside'): (2014, 17.1),
            ('smt', 'share'): (3482, 29.4), ('smt', 1): (1025, 52.9), ('smt', 5): (1025, 51.1), ('smt', 10): (1025, 50.9), ('smt', 20): (1025, 50.9), ('smt', 'both'): (2457, 49.5),
            ('smt', 'hindsight'): (1025, 75.8), ('strong weak', 'first'): (1093, 63.1), ('strong weak', 'near strong'): (226, 27.9), ('strong weak', 'halfway'): (239, 52.3),
            ('strong weak', 'near weak'): (628, 79.9), ('turtle', 1): (339, 50.1), ('turtle', 4): (341, 44.6), ('turtle', 'plus one 1'): (2259, 49.7),
            ('turtle', 'plus one 5'): (2283, 50.1), ('quarterly', 'week'): (19445, 49.9), ('quarterly', 'month'): (5343, 48.8), ('quarterly', 'year'): (441, 44.9)},
    'ecb': {('order block', 'all'): (1670, 28.8), ('fvg', 'filled'): (4657, 83.0), ('fvg', 'holds'): (4368, 24.3), ('sweep', 4): (341, 49.7), ('breaker', 'both'): (1309, 33.8), ('ote', '62%'): (1332, 31.8), ('smt', 10): (731, 51.3), ('strong weak', 'first'): (669, 64.9),
            ('turtle', 'plus one 1'): (1530, 50.2), ('quarterly', 'week'): (12510, 50.8)},
}
RANGES = {('turtle', 1): (44.4, 55.6), ('turtle', 'plus one 1'): (47.7, 52.3), ('quarterly', 'week'): (49.0, 51.0), ('quarterly', 'month'): (47.9, 52.1), ('quarterly', 'year'): (42.9, 57.1)}

for bank, rows in PUBLISHED.items():
    rates = smc.bank_rates(bank)
    charts, pairs = smc.bank_charts(rates)
    groups = smc.bank_groups(rates)
    smc.prepare(charts, pairs, True)
    count = {}
    for row, _, _, right in smc.market():
        if right is not None:
            n, good = count.get(row, (0, 0))
            count[row] = n + 1, good + right
    for row, found in groups.items():
        count[row] = len(found), sum(right for _, right in found)
    for row, (n, percent) in rows.items():
        got = count[row][0], round(100 * count[row][1] / count[row][0], 1)
        assert got == (n, percent), '%s %s: published %s, counted %s' % (bank, row, (n, percent), got)
    if bank == 'fed':
        for row, wanted in RANGES.items():
            assert tuple(round(x, 1) for x in smc.group_spread(groups[row])) == wanted, row
    print('%s: all %d published numbers counted again' % (bank, len(rows)))

# smt_pairs.py, all pairs that move together: (new highs and lows, SMT cases with a result, percent right)
for bank, wanted in (('fed', (17693, 5079, 50.6)), ('ecb', (15075, 4177, 49.8))):
    rates, (ranked, enough), found = smc.bank_rates(bank), smt_pairs.choose(smc.bank_rates('fed')), []
    for cor, one, other in ranked[:enough]:
        pair = smt_pairs.two_charts(rates, one, other, cor < 0)
        found.append(smt_pairs.count(pair, [chart.path for chart in pair]))
    got = sum(r[0] for r in found), sum(r[2] for r in found), round(smt_pairs.percent(found), 1)
    assert (enough, got) == (18, wanted), '%s, SMT pairs: published %s, counted %s' % (bank, wanted, got)
    print('%s: SMT divergence on %d pairs counted again' % (bank, enough))

# one day later, only the pairs that are not in the main table
smt_pairs.DAYS, old = 1, {frozenset(p) for p in smc.PAIRS}
for bank, wanted in (('fed', (16, 4548, 50.5)), ('ecb', (16, 3758, 51.2))):
    rates, (ranked, enough), found = smc.bank_rates(bank), smt_pairs.choose(smc.bank_rates('fed')), []
    for cor, one, other in ranked[:enough]:
        if frozenset((one, other)) not in old:
            pair = smt_pairs.two_charts(rates, one, other, cor < 0)
            found.append(smt_pairs.count(pair, [chart.path for chart in pair]))
    got = len(found), sum(r[2] for r in found), round(smt_pairs.percent(found), 1)
    assert got == wanted, '%s, SMT pairs after one day: published %s, counted %s' % (bank, wanted, got)
    print('%s: SMT divergence on %d new pairs counted again, one day later' % (bank, len(found)))
