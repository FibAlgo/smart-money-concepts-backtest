# 未来函数：你的回测是不是提前看到了答案？

[English](LOOK-AHEAD.md) · **简体中文**

一条简单的规则：见到波段高点（两边的 K 线都比它低）就做空，见到波段低点就做多。十根 K 线之后，2,715 次里有 **93.7%** 走对了方向。可这些 K 线是电脑随机生成的，本来就没有规律。换成从“当时能知道这是高低点”的那根 K 线算起，只剩 **51.5%**，和抛硬币差不多。

<img src='charts/look-ahead.zh-CN.svg' alt='随机 K 线上的一个波段高点。标记画在高点上，从那根算起，方向对的占 93.7%；可标记要过十根 K 线才出现，从出现的那根算起，只有 51.5%。'>

**第一个数字为什么这么高？** 一个高点能被标出来，正是因为后面十根 K 线都没有超过它。标记画在高点上，却要再过十根 K 线才会出现。回测时在被标记的那根 K 线上进场，等于已经知道后面十根怎么走。这就是未来函数，也叫前视偏差（look-ahead bias）。

为什么不是 100%？因为比的是收盘价：后面的 K 线没有超过那个高点，收盘价仍可能比被标记那根的收盘价高一点。

标记本身没有错。用来画图，它的位置是对的。只是在那根 K 线上，你还拿不到这个信号。

**不写代码，也能在图上查。** 如果一个指标的箭头或标签总是正好落在最高点、最低点上，就要问一句：它是什么时候出现的？在 TradingView 里打开“K 线回放”（Bar Replay），从某个标签前面一点开始，一根一根往前走。如果标签是后来才出现、又画回前面的 K 线上，就从它出现的那根算起。TradingView 的官方手册也讲了这个问题：[Plotting in the past](https://www.tradingview.com/pine-script-docs/concepts/repainting/#plotting-in-the-past)（英文）。

## 自己跑一遍

高低点来自 [smart-money-concepts](https://github.com/joshyattridge/smart-money-concepts) 的 `swing_highs_lows`，这是一个很多人用的 Python 库，用来识别高低点、FVG、订单块等形态。完整脚本如下，也在 [`examples/look_ahead.py`](examples/look_ahead.py)：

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

每两行是一组：先是从被标记的那根算起，再是从确认的那根算起。`right in` 后面是方向对的比例，`cases` 是次数。

标记事先知道的越多，结果就越好看。我们看的是后面十根 K 线：`swing_length` 是 5 时，它知道其中一半；是 10 时全都知道；是 20 时，还多知道十根。

**一张图可能是碰巧，** 所以又随机生成了 100 张（[脚本](examples/look_ahead_100_charts.py)）：

| `swing_length` | 从哪根算起 | 上面脚本的结果 | 100 张图的平均 | 最低到最高 |
|---:|---|---:|---:|---:|
| 5 | 被标记的那根 | 74.8% | 75.2% | 73.9%–76.5% |
| 5 | 5 根之后 | 50.2% | 50.1% | 48.6%–51.3% |
| 10 | 被标记的那根 | **93.7%** | 93.6% | 92.4%–94.8% |
| 10 | 10 根之后 | **51.5%** | 50.8% | 48.4%–52.9% |
| 20 | 被标记的那根 | 96.9% | 96.8% | 95.5%–97.8% |
| 20 | 20 根之后 | 50.9% | 52.0% | 47.0%–54.8% |

## 两种正确的用法

**1. 省事的：把标记往后移。** `mark.shift(swing_length)` 把每个标记移到确认它的那根 K 线上，上面的脚本就是这样做的。不过，还会留下一点未来信息。如果一个高点之后又出现更高的高点，中间没有标出低点，这个函数就只保留更高的那个。跑完整个文件，前一个标记已经不见了，可实盘时你是会照着它进场的。`swing_length` 是 10 或 20 时，消失的多半是做错的那些，因为价格后来越过了它们。

**2. 准确的：一根一根地喂。** [这个库的作者建议这样用](https://github.com/joshyattridge/smart-money-concepts/issues/34#issuecomment-2108743861)：每来一根新 K 线，只把到目前为止的 K 线传给函数。刚被这根 K 线确认的高低点，就在 `.iloc[-1 - swing_length]`。这样慢一些，但不会混进任何未来信息。

还是那 100 张随机图，只有第二种方法，三种设置下都和抛硬币差不多：

| `swing_length` | 往后移 | 一根一根地喂 | 后来消失的标记 | 其中方向对的 |
|---:|---:|---:|---:|---:|
| 5 | 50.1% | 50.0% | 5.8% | 48.6% |
| 10 | 50.8% | 50.0% | 6.4% | 37.9% |
| 20 | 52.0% | 50.2% | 7.1% | 27.0% |

`swing_length` 是 20 时，往后移还是好看了两个百分点。听起来不多，可很多人找的，也不过是一条比运气好两个百分点的规则。GitHub 用户 nyambati 用真实的 EUR/USD K 线逐根回放，[也发现往后移之后仍残留未来信息](https://github.com/joshyattridge/smart-money-concepts/pull/95#issuecomment-5759603352)（英文）。

“一根一根地喂”那一列，脚本用了更快的算法。我们拿它和真的逐根传给这个库的结果对过，标记完全一样。

## 用 backtesting.py 的完整例子

[backtesting.py](https://github.com/kernc/backtesting.py) 的 `next()` 只能看到目前为止的 K 线，`init()` 拿到的却是整个文件。所以在 `init()` 里算的指标，数值虽然是一根一根给出来的，算的时候却可能已经用到了后面的 K 线。下面是同一条规则，只是取高低点的方式有三种。数据是 backtesting.py 自带的 5,000 根 EUR/USD 小时 K 线。脚本也在 [`examples/look_ahead_backtest.py`](examples/look_ahead_backtest.py)：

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

三行依次是：一次算完整个文件（错的）、往后移、一根一根地喂。每行是交易次数、盈利的占比和总收益。

- **这条规则是亏钱的。** 放在这里只是为了演示代码怎么写，不是策略。
- **往后移，会少算一半亏损。** 少掉的 43 笔，实盘时是会进场的，只是它们的标记后来被另一个高低点取代了。
- `bos_choch` 和 `ob` 要用高低点作输入，同样只能给它们到目前为止的 K 线。

## 你自己的规则，用到未来函数了吗？

把数据的最后一段删掉，再跑一遍。如果前面的信号多了、少了或者变了，说明规则用到了后面的 K 线。

[`your_rule.py`](https://github.com/FibAlgo/technical-analysis-vs-coin-flip/blob/main/your_rule.py) 会自动做这项检查，可以直接用你从 TradingView 或 MT5 导出的文件，规则写在一个函数里就行。一旦发现规则用到了后面的价格，它会提示 `CAREFUL: this rule uses prices from after the signal`。我们把本页的高低点放进去试过：从被标记的那根算起，20 张随机图它全都报警；往后移的标记里残留的那一点，20 张图也全都查到了。它在大约 300 个位置截断检查，更少见的泄漏仍有可能漏掉。

---

2026 年 12 月 24 日，在全新安装的 Python 3.10、3.13 和 3.14 上运行，smartmoneyconcepts 0.0.27，backtesting 0.6.6（numpy 2.5.5、pandas 3.1.2；Python 3.10 上是 numpy 2.2.6、pandas 2.3.3）。三个版本的结果都和上面一致。

本页属于[聪明钱概念（SMC / ICT）回测](README.zh-CN.md)：每条规则都和随机行情放在一起比。你也可以[在浏览器里测自己的 K 线](https://fibalgo.github.io/smart-money-concepts-backtest/?lang=zh)。仅供学习和研究，不构成投资建议。

想在自己的 TradingView 图上看到高低点、订单块和 FVG？我们有 [35 个免费指标](https://fibalgo.com/zh/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=look-ahead-zh)，注册免费账号就能用：填邮箱，再输入 6 位验证码。它们只负责标出位置，所以也请照本页的方法问一句：这个标记是什么时候出现的？
