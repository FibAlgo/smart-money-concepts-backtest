'''The count of look_ahead.py on 100 random charts, and what the shifted marks still know about the future: LOOK-AHEAD.md

    pip install smartmoneyconcepts
    python look_ahead_100_charts.py
'''
import numpy as np
import pandas as pd
from smartmoneyconcepts import smc

CHARTS, N = 100, 50_000


def chart(seed):
    '''The random chart of look_ahead.py'''
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, N)))
    open_ = np.r_[100, close[:-1]]
    high = np.maximum(open_, close) * (1 + abs(rng.normal(0, 0.0005, N)))
    low = np.minimum(open_, close) * (1 - abs(rng.normal(0, 0.0005, N)))
    return pd.DataFrame({'open': open_, 'high': high, 'low': low, 'close': close})


def live(candles, length):
    '''The marks you would have seen candle by candle, each on its own candle

    Of several highs without a low between them, the function keeps only the highest. So a new one shows up if it goes further
    than those before it, and the one before disappears. Giving the function the candles one by one finds the same marks, but on
    50,000 candles that takes far longer.
    '''
    high, low = candles['high'], candles['low']
    kind = np.where(high == high.shift(-length).rolling(2 * length).max(), 1,
                    np.where(low == low.shift(-length).rolling(2 * length).min(), -1, 0))
    out, side, furthest = np.full(N, np.nan), 0, 0
    for i in np.flatnonzero(kind):
        reach = high.iat[i] if kind[i] == 1 else -low.iat[i]
        if kind[i] != side or reach > furthest:
            out[i], side, furthest = kind[i], kind[i], reach
    return pd.Series(out)


def main():
    for length in 5, 10, 20:
        shares, seen, gone, gone_right = {}, 0, 0, 0
        for seed in range(1, CHARTS + 1):
            candles = chart(seed)
            move = candles['close'].shift(-10) - candles['close']
            mark = smc.swing_highs_lows(candles, swing_length=length)['HighLow']
            mark.iloc[[0, -1]] = np.nan
            first = live(candles, length)
            for name, signal in ('on the marked candle', mark), ('shifted', mark.shift(length)), ('candle by candle', first.shift(length)):
                shares.setdefault(name, []).append(100 * ((move * -signal).dropna() > 0).mean())
            lost = (move * -first.where(mark.isna()).shift(length)).dropna()  # marks that a later one has replaced
            seen, gone, gone_right = seen + first.count(), gone + len(lost), gone_right + (lost > 0).sum()
        for name, share in shares.items():
            print('swing_length %2d  %-20s  average %.1f%%, lowest %.1f%%, highest %.1f%%' % (length, name, np.mean(share), min(share), max(share)))
        print('swing_length %2d  %.1f%% of the marks disappear later, and only %.1f%% of those were right' % (length, 100 * gone / seen, 100 * gone_right / gone))


if __name__ == '__main__':
    main()
