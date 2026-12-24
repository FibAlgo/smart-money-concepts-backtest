'''The same swing signal on random candles, counted from two different candles. Why the first number is so high: LOOK-AHEAD.md

    pip install smartmoneyconcepts
    python look_ahead.py              the random chart in LOOK-AHEAD.md
    python look_ahead.py 2            another random chart
'''
import sys

import numpy as np
import pandas as pd
from smartmoneyconcepts import smc

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rng, n = np.random.default_rng(seed), 50_000
close = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))  # a random walk: there is nothing to find
open_ = np.r_[100, close[:-1]]
high = np.maximum(open_, close) * (1 + abs(rng.normal(0, 0.0005, n)))
low = np.minimum(open_, close) * (1 - abs(rng.normal(0, 0.0005, n)))
candles = pd.DataFrame({'open': open_, 'high': high, 'low': low, 'close': close})
move = candles['close'].shift(-10) - candles['close']  # from each candle to the one 10 candles later

for length in 5, 10, 20:
    mark = smc.swing_highs_lows(candles, swing_length=length)['HighLow']  # 1 on a swing high, -1 on a swing low
    mark.iloc[[0, -1]] = np.nan  # the function also marks both ends of the data, those aren't swings
    for start, signal in ('on the marked candle', mark), ('%d candles later' % length, mark.shift(length)):
        right = (move * -signal).dropna() > 0  # lower after a swing high, higher after a swing low
        print('swing_length %2d, counted %-20s  right in %.1f%% of %s cases' % (length, start, 100 * right.mean(), format(len(right), ',')))
