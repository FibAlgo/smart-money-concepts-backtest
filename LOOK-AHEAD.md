# Look-ahead bias: is your backtest seeing the future?

**English** · [简体中文](LOOK-AHEAD.zh-CN.md)

Take a simple rule: sell every swing high, a top with lower candles on both sides, and buy every swing low. Ten candles later, price had moved the right way in **93.7%** of 2,715 cases. But a computer made these candles up at random. There is nothing to find in them. Counted from the candle on which you could have known about the swing, it was **51.5%**. That's about a coin flip.

<img src='charts/look-ahead.svg' alt='A swing high on random candles. The mark stands on the high, and counted from there it was right in 93.7% of the cases. But it appears only ten candles later, and counted from there it was right in 51.5%.'>

**Why is the first number so high?** A high only gets its mark because the next ten candles stayed below it. The mark is drawn on the high, but it appears ten candles later. A backtest that trades on the marked candle already knows those ten candles. This is called look-ahead bias.

Why isn't it 100%? Because we compare closing prices. A later candle can stay below the high and still close a little above the close of the marked candle.

The mark itself isn't wrong. It's in the right place for a drawing. It just isn't a signal that you could have had on that candle.

**No code? Check it on your chart.** If an indicator puts its arrows or labels exactly on the tops and bottoms, ask when they appeared. In TradingView, start Bar Replay a little before one of them and go forward candle by candle. Does the label show up late, and on an older candle? Then judge it from the candle on which it showed up. TradingView's manual explains this under [Plotting in the past](https://www.tradingview.com/pine-script-docs/concepts/repainting/#plotting-in-the-past).

## Try it yourself

The swings come from `swing_highs_lows` in [smart-money-concepts](https://github.com/joshyattridge/smart-money-concepts), a popular Python package that finds these patterns. The whole script, also as [`examples/look_ahead.py`](examples/look_ahead.py):

```python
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
```

```
swing_length  5, counted on the marked candle  right in 74.8% of 5,277 cases
swing_length  5, counted 5 candles later       right in 50.2% of 5,277 cases
swing_length 10, counted on the marked candle  right in 93.7% of 2,715 cases
swing_length 10, counted 10 candles later      right in 51.5% of 2,715 cases
swing_length 20, counted on the marked candle  right in 96.9% of 1,381 cases
swing_length 20, counted 20 candles later      right in 50.9% of 1,381 cases
```

The more the mark already knows, the better it looks. With a `swing_length` of 5 it knows half of the ten candles we count, with 10 all of them, and with 20 another ten after that.

**One chart can be a fluke,** so here are 100 of them ([script](examples/look_ahead_100_charts.py)):

| `swing_length` | Counted from | The chart above | Average of 100 charts | Lowest to highest |
|---:|---|---:|---:|---:|
| 5 | the marked candle | 74.8% | 75.2% | 73.9% to 76.5% |
| 5 | 5 candles later | 50.2% | 50.1% | 48.6% to 51.3% |
| 10 | the marked candle | **93.7%** | 93.6% | 92.4% to 94.8% |
| 10 | 10 candles later | **51.5%** | 50.8% | 48.4% to 52.9% |
| 20 | the marked candle | 96.9% | 96.8% | 95.5% to 97.8% |
| 20 | 20 candles later | 50.9% | 52.0% | 47.0% to 54.8% |

## Two ways to do it right

**1. Quick: shift the marks.** `mark.shift(swing_length)` moves each one to the candle that confirms it, as in the script above. A little of the future stays in, though. When a swing high is followed by a higher one, with no swing low marked between them, the function keeps only the higher one. In the finished file the first mark is gone, but live you would have traded it. With a `swing_length` of 10 or 20, the marks that disappear are mostly the wrong ones, because price went on past them.

**2. Exact: candle by candle.** This is what [the package's author recommends](https://github.com/joshyattridge/smart-money-concepts/issues/34#issuecomment-2108743861): on every new candle, pass only the candles so far. The swing that this candle confirms then stands at `.iloc[-1 - swing_length]`. It's slower, but nothing from the future gets in.

On the same 100 random charts, only the exact way comes out at a coin flip with all three settings:

| `swing_length` | Shifted | Candle by candle | Marks that disappear later | How many of those were right |
|---:|---:|---:|---:|---:|
| 5 | 50.1% | 50.0% | 5.8% | 48.6% |
| 10 | 50.8% | 50.0% | 6.4% | 37.9% |
| 20 | 52.0% | 50.2% | 7.1% | 27.0% |

With 20, the shifted marks are still two points too good. That sounds like little, but a rule that beats luck by two points is what many people are looking for. nyambati [found the same leftover](https://github.com/joshyattridge/smart-money-concepts/pull/95#issuecomment-5759603352) by replaying real EUR/USD candles.

For the exact way, the script takes a shortcut to be quicker. We compared it with the package itself, fed one candle at a time, and got the same marks.

## A working example with backtesting.py

[backtesting.py](https://github.com/kernc/backtesting.py) gives `next()` only the candles so far, but `init()` gets the whole file. An indicator that is calculated in `init()` can therefore see the future, even though its values are handed out one by one. Here is one rule with all three ways to give it the swings, on the 5,000 hourly EUR/USD candles that come with backtesting.py. Also as [`examples/look_ahead_backtest.py`](examples/look_ahead_backtest.py):

```python
from backtesting import Backtest, Strategy
from backtesting.test import EURUSD  # 5,000 hourly candles that come with backtesting.py
from smartmoneyconcepts import smc

L = 10  # swing_length


def swings(candles):
    mark = smc.swing_highs_lows(candles, swing_length=L)['HighLow'].fillna(0)  # 1 on a swing high, -1 on a swing low
    mark.iloc[[0, -1]] = 0  # the function also marks both ends of the data, those aren't swings
    return mark


class WholeFile(Strategy):  # WRONG: init() gets the whole file, so every mark already knows the candles after it
    def init(self):
        self.marks = self.I(swings, self.data.df)

    def mark(self):
        return self.marks[-1]

    def next(self):
        mark = self.mark()
        if mark == -1:
            self.buy()
        elif mark == 1:
            self.sell()


class Shifted(WholeFile):  # quick: the same marks, each one moved to the candle that confirms it
    def init(self):
        self.marks = self.I(lambda candles: swings(candles).shift(L, fill_value=0), self.data.df)


class CandleByCandle(WholeFile):  # exact: inside next(), self.data.df holds only the candles so far
    def init(self):
        pass

    def mark(self):
        return swings(self.data.df).iloc[-1 - L] if len(self.data) > 2 * L else 0


for strategy in WholeFile, Shifted, CandleByCandle:
    result = Backtest(EURUSD, strategy, commission=0.0002, exclusive_orders=True, finalize_trades=True).run()
    print('%-15s %d trades, %.1f%% won, return %.1f%%' % (strategy.__name__, result['# Trades'], result['Win Rate [%]'], result['Return [%]']))
```

```
WholeFile       256 trades, 94.5% won, return 197.9%
Shifted         256 trades, 37.9% won, return -10.2%
CandleByCandle  299 trades, 36.8% won, return -19.8%
```

- **The rule loses.** It's here to show the wiring, it isn't a strategy.
- **Shifting hides half of the loss.** It misses 43 trades. Live you would have taken them, but a later swing has replaced their marks.
- `bos_choch` and `ob` take the swings as input. Give them only the candles so far, too.

## Does your own rule see the future?

Delete the last part of your data and run the rule again. If an older signal appears, disappears or changes, the rule used later candles.

[`your_rule.py`](https://github.com/FibAlgo/technical-analysis-vs-coin-flip/blob/main/your_rule.py) does this for you, on your own TradingView or MetaTrader 5 file. You write your rule in one function. If the script notices that it uses later prices, it says so: `CAREFUL: this rule uses prices from after the signal`. We gave it the swings from this page on 20 random charts. It warned about the marked candle on all of them, and it also noticed the little that is left in the shifted marks on all of them. It cuts the chart at about 300 places, so a leak that is rarer still can slip through.

---

Run on 24 December 2026 in fresh installs of Python 3.10, 3.13 and 3.14, with smartmoneyconcepts 0.0.27 and backtesting 0.6.6 (numpy 2.5.5 and pandas 3.1.2; on Python 3.10, numpy 2.2.6 and pandas 2.3.3). All three print the numbers above.

This page belongs to [a count of ICT and SMC rules next to a coin flip](README.md). You can [run it on your own chart in the browser](https://fibalgo.github.io/smart-money-concepts-backtest/).

Want swings, order blocks and fair value gaps drawn on your own TradingView chart? [35 of our indicators are free](https://fibalgo.com/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=look-ahead) with an account: an email address and a 6-digit code. They only mark the place, so ask them the same question: when did the mark appear?
