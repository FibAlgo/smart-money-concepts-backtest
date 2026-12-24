'''One rule in backtesting.py, three ways to give it the swings. Only the first one sees the future. More: LOOK-AHEAD.md

    pip install smartmoneyconcepts backtesting
    python look_ahead_backtest.py
'''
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
