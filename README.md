# Do smart money concepts (ICT, SMC) beat a coin flip?

**English** · [简体中文](README.zh-CN.md)

[![tests](https://github.com/FibAlgo/smart-money-concepts-backtest/actions/workflows/tests.yml/badge.svg)](https://github.com/FibAlgo/smart-money-concepts-backtest/actions/workflows/tests.yml)

Every rule here is counted twice: on real prices, and on 1,000 made-up markets where only luck decides. Order blocks, fair value gaps, liquidity sweeps, SMT divergence, breaker blocks, OTE and more, in one Python file. It comes with nine dollar exchange rates, the oldest since 1974, and also runs **on the chart you download from TradingView or MetaTrader 5**.

**No Python? [Drop your file on this page](https://fibalgo.github.io/smart-money-concepts-backtest/)** and see it in your browser. The file stays on your computer.

**Is your backtest too good to be true?** We tried one swing signal on random candles. Ten candles later it was right in 93.7% of the cases, or in 51.5%. The only difference is the candle you count from. [Why, and how to check your own rule](LOOK-AHEAD.md)

<img src='charts/overview.svg' alt='How often smart money rules were right on exchange rates since 1974, next to what pure luck gives. Ten of the eleven rows lie inside the range of luck. Fair value gaps were filled a little less often than on luck.'>

**Luck isn't always 50%.** The made-up markets repeat every real move at its real size. A coin only decides up or down: one coin a day, the same for all nine rates. Take an order block: when price comes back, the bottom of the block is usually closer than the high it has to pass. So even on pure luck, the new high comes first only about 30% of the time.

1. **SMT divergence:** ten days after the high, price had turned in 76% of the cases. That looks good, but pure luck gives 76% too: a high only becomes a high because price falls after it. You can't know it until five days later. Counted from that day, price had turned in 50.9% of 1,025 cases ten days later. Pure luck gives 47.7% to 52.4%.
2. **Order block:** 2,461 times price came back to a block and then, within a year, either made a new high or fell below the block. The new high came first in 30.4% of the cases, the break in all others. Pure luck gives 27.9% to 31.3%. A new high is above every price since price left the block. Bearish blocks are counted in mirror image.
3. **Fair value gap:** most gaps do get filled. On the Federal Reserve's rates, 79.2% of 7,998 weekly gaps were filled completely within 52 weeks. But pure luck fills 80.5% to 84.5%. Only the years before 1999 fell short. On the European Central Bank's rates, which start in 1999, 83.0% were filled, and luck gives 79.8% to 84.8%. Once price was back at a gap, a new high came before a break in 24.3% of 7,164 cases. Pure luck gives 23.3% to 25.4%, because the high is usually farther away.
4. **Liquidity sweep:** four weeks after a high was swept, price was lower than at the end of the sweep week in 47.1% of 502 cases (after a swept low: higher). Pure luck gives 45.1% to 54.8%.

Ten of the eleven rows in the picture lie inside the range of luck. The one outside, gaps that were filled, lies below luck on the Fed's rates but not on the second set of rates, so we don't count it as a finding. That doesn't prove the rules useless, and a low number doesn't mean that the opposite trade pays.

**Of the main counts, only one came out above luck: breaks of structure (BOS, CHoCH and MSS together).** The start of the move is on one side of price, a target just as far away on the other. After a break, price touched the target first in 57.5% of 854 cases. Pure luck gives 45.2% to 54.7%. The lead comes mostly from the years before 1999 (61.8%, luck: 43.5% to 56.4%). Since 1999 it's 55.0% on the Fed's rates (luck: 43.9% to 56.6%) and 53.5% on the European Central Bank's (luck: 44.0% to 56.5%), and luck alone can explain both. Before 1999, weeks without any break also went on in the direction of the last ten weeks more often than on luck, so part of the lead is that rates trended in those years. It isn't a win rate, and this count isn't in the picture. [How it's counted](#what-exactly-is-counted)

<a href='https://fibalgo.github.io/smart-money-concepts-backtest/'><img src='charts/do-ict-rules-beat-a-coin-flip.webp' alt='Silent film, 30 seconds: do ICT rules beat a coin flip? Four tests on the Federal Reserve’s exchange rates since 1974, each next to 1,000 made-up markets where only luck decides. Liquidity sweep: 47.1% of 502 cases, pure luck 45.1% to 54.8%. Order block: 30.4% of 2,461, luck 27.9% to 31.3%. SMT divergence: 50.9% of 1,025, luck 47.7% to 52.4%. OTE: 32.6% of 2,014, luck 29.9% to 33.9%. None of the four can be told apart from chance. These are not win rates. At the end: test your own chart in the browser.' width='800'></a>

Four of these rows in 30 seconds, no sound. Share it if you like: [the film as MP4](https://github.com/FibAlgo/smart-money-concepts-backtest/raw/media/do-ict-rules-beat-a-coin-flip.mp4).

**Who else has tested this?** Others have counted far more cases than we have, among them 646,651 order blocks and 2.5 million fair value gaps. [Here are the counts we found](WHO-TESTED-ICT.md), concept by concept, each next to a control group and to ours.

**Want to see these zones on your own TradingView chart?** Our [free indicators](https://fibalgo.com/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme-top) draw order blocks, fair value gaps, sweeps and killzones. You need a free account: an email address and a 6-digit code. They mark the zone. Whether it holds is what this page counts.

**What is missing?** The Federal Reserve publishes one rate a day, so there are no real wicks, no intraday candles, no gold and no stocks. The numbers say how often price got there, not what a trade earned. So test your own chart: gold, Bitcoin or NQ, 5-minute candles too.

The picture shows only the main counts. `smc_backtest.py` makes 61 in all, and 14 lie outside their range, where luck alone would put about three. Nine of those 14 are one question asked in nine ways: how often does price come back into a gap and fill it? The other five lie only just outside. [How each rule is counted](#what-exactly-is-counted)

## Test your own chart

**In the browser:** open [fibalgo.github.io/smart-money-concepts-backtest](https://fibalgo.github.io/smart-money-concepts-backtest/) and choose your file. It runs this same script, and nothing is uploaded.

**On the command line:**

```
git clone https://github.com/FibAlgo/smart-money-concepts-backtest
cd smart-money-concepts-backtest
python smc_backtest.py my_chart.csv
```

Python 3.8 or later, nothing to install. No git? Download [the script](https://raw.githubusercontent.com/FibAlgo/smart-money-concepts-backtest/main/smc_backtest.py) alone and put it next to your file. Your file stays on your computer.

You can try it with the two files in [`examples/`](examples). They are made up by a random number generator, so there is nothing to find in them:

```
$ python smc_backtest.py examples/random_tradingview.csv examples/random_mt5.csv

                                    cases    real  coin-flip range                bullish bearish
Order block holds                     862   36.5%   33.6% to 39.4%  inside          34.5%   38.6%
Fair value gap fills                1,910   81.1%   80.1% to 86.4%  inside          80.9%   81.3%
Fair value gap holds                1,694   22.3%   19.3% to 23.1%  inside          23.2%   21.2%
Liquidity sweep reverses              176   42.0%   42.1% to 57.2%  BELOW           45.5%   39.4%
Breaker block turns price away        390   41.8%   32.2% to 43.2%  inside          43.1%   40.4%
Mitigation block turns price away     280   42.9%   32.2% to 44.5%  inside          45.7%   40.1%
OTE pullback resumes the move         680   31.6%   29.5% to 36.3%  inside          30.9%   32.4%
SMT divergence reverses                68   44.5%   41.1% to 58.9%  inside          55.0%   33.3%
Weak high or low breaks first          70   51.4%   45.9% to 76.3%  inside          64.3%   42.9%
Turtle Soup reverses                  115   51.3%   41.5% to 58.1%  inside          51.9%   50.8%
```

- **inside:** can't be told apart from chance.
- **ABOVE, BELOW:** outside the range. Chance alone does that about once in 20 rows, so try another period or market before you believe it. The BELOW in this example is pure luck: the prices are made up.
- **too few cases:** fewer than 30.
- **bullish, bearish:** the coin-flip markets have no trend. If your market mostly went one way, the setups in that direction look better than they are, so trust the total more than these two columns.
- **Fair value gaps in a strong trend:** price comes back for fewer of them, so `Fair value gap fills` comes out lower than on luck. On 300 random charts that rose about 14-fold in 3,000 candles, it was BELOW on 15% of them. On 200 random charts without a trend, it was BELOW on 4.5%.

The last decimal can differ from computer to computer.

| Where is the file from? | How do you get it? |
|---|---|
| **MetaTrader 5,** free | Press Ctrl+U, choose the symbol and open the Bars tab. Pick the timeframe and the dates, click Request, then Export Bars. |
| **TradingView,** Plus plan or higher | Choose Download chart data from the menu in the upper toolbar. You get the candles that your chart has loaded, so scroll left first. |
| **Dukascopy,** free | The CSV files of its [Historical Data Export](https://www.dukascopy.com/swiss/english/marketwatch/historical/) work as they are: forex, gold, indices. |
| **Binance,** free | The [public candle files](https://data.binance.vision/) work as they are. |
| **Anywhere else** | A CSV with time, open, high, low and close. Daily files from investing.com or Nasdaq work too, and so does a file that a European Excel saved with decimal commas. |

It needs at least 300 candles; 3,000 or more tell you much more.

**SMT divergence needs two files** with the same candle size: `python smc_backtest.py nq.csv es.csv`. If the two move against each other, like EUR/USD and the dollar index, the second one is read upside down.

`--details` prints every row. `--svg result.svg` draws the picture for your chart. 3,000 candles take about half a minute, 20,000 a few minutes; `--coins 200` is quicker, but the range gets rougher.

## London sweeps Asia: does price come back?

On candles of 1 hour or less, the script also counts killzones: Asia 20:00 to 00:00, London 02:00 to 05:00 and New York 07:00 to 10:00, in New York time. London passes only the high or only the low of the Asian range. Is its last close back inside that range? Then the same for New York after London.

On a 1-hour gold chart, our [open-source TradingView indicator](https://github.com/FibAlgo/free-tradingview-indicators/blob/main/indicators/ict-session-killzones-sweep-outcome-record.pine) counted 805 such London sweeps up to 24 December 2026. Price was back inside after 38% of them. Is that more than luck? The indicator can't tell. This script can, on your own file. It uses the same rule. On the same candles, the two counts differ by no more than the first and the last night and days after a gap in the data. Your broker's candles will give other numbers. Here with made-up prices:

```
$ python smc_backtest.py examples/random_mt5_year.csv --tz NY+7

                         cases    real  coin-flip range                   high     low  the same windows at other hours
London sweeps Asia         188   26.1%   19.7% to 32.0%  inside          21.2%   31.5%  20.7% to 40.3%, higher at 14 of 18
New York sweeps London     207   32.9%   25.4% to 37.1%  inside          28.7%   36.8%  18.8% to 35.6%, higher at 5 of 19
```

- **coin-flip range:** what pure luck gives with your own candles. Each one keeps its size and its time of day, a coin decides whether it goes up or down.
- **high, low:** the result after a sweep of the high, and after a sweep of the low.
- **the same windows at other hours:** both windows moved by 1 to 23 hours. If many other hours come back as often, it isn't the killzone. Some hours are busier than others, so `--details` shows what luck gives at each of them ([example](results/example_killzones.txt)).
- **Back inside isn't a profit.** It only says where the last candle of the window closed.
- **1-hour candles are best.** The windows start and end on the hour, so 15-minute candles give the same count, but a file with as many rows covers only a quarter of the days.

**Which clock does your file use?** TradingView and Dukascopy name it in the file, there is nothing to do. MetaTrader writes the clock of your broker's server and doesn't say which one that is. The script doesn't guess, so tell it:

| Your broker's clock | First candle of the week, on Monday | Add |
|---|---|---|
| 7 hours ahead of New York all year, as with many brokers | Forex 00:00, gold 01:00 | `--tz NY+7` |
| 2 hours ahead of London all year. Summer time starts on the European date | The same, but one hour earlier for two or three weeks in March and one week around the end of October | `--tz LONDON+2` |
| 3 hours ahead of UTC all year, no summer time | Forex 00:00 in summer and 01:00 in winter, gold an hour later | `--tz UTC+3` |

Then check the line about your weeks. On a New York clock, forex opens on Sunday at 17:00, gold and US futures at 18:00. If your weeks start at another hour, or some of them an hour off, the clock is wrong. Only a holiday can add an odd one.

## What exactly is counted?

On your own file, every week or day below is one candle. Each rule is written for one direction here, the other one is its mirror image.

| Concept | It counts as right when | Cases | Real | Pure luck |
|---|---|---:|---:|---:|
| **Order block** | The last falling candle at a swing low, wicks included. Price closes above it, comes back and makes a new high before it falls below the block (a wick is enough). | 2,461 | 30.4% | 27.9–31.3% |
| **Fair value gap, filled** ([guide](https://fibalgo.com/education/fair-value-gap-and-order-block?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | The low of a candle lies above the high of the candle two before it. Within 52 weeks, price comes back down through the whole gap, to the high of that first candle. Touching it is enough. | 7,998 | 79.2% | 80.5–84.5% |
| **Fair value gap, holds** | Price comes back to the gap and makes a new high before it falls below the gap. | 7,164 | 24.3% | 23.3–25.4% |
| **Liquidity sweep** ([guide](https://fibalgo.com/education/liquidity-sweep?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | A weekly candle passes a swing high, five lower highs on each side, for the first time and closes back below it. Four weeks later the close is lower. | 502 | 47.1% | 45.1–54.8% |
| **Breaker block** ([guide](https://fibalgo.com/education/breaker-block?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | Price leaves an order block, passes the old high, then a candle closes below the block. Price comes back up to it and makes a new low before it gets through. | 1,017 | 34.3% | 30.1–36.2% |
| **Mitigation block** | The same, but price never passed the old high. | 899 | 35.9% | 31.3–37.5% |
| **OTE** ([guide](https://fibalgo.com/education/ote-trading?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | Price breaks an old high, then gives back 62% of the leg. It makes a new high before it falls below the start of the leg. | 2,014 | 32.6% | 29.9–33.9% |
| **SMT divergence** ([guide](https://fibalgo.com/education/smt-divergence?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | GBP/USD makes a higher swing high, EUR/USD doesn't, or the other way round. Ten days after the high is confirmed, price is lower. Also AUD with NZD and JPY with CHF. | 1,025 | 50.9% | 47.7–52.4% |
| **Strong and weak highs** ([guide](https://fibalgo.com/education/strong-high-weak-high?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | In an uptrend, price passes the weak high before the strong low. | 1,093 | 63.1% | 57.5–65.8% |
| **Turtle Soup** ([guide](https://fibalgo.com/education/turtle-soup-trading?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | A weekly candle passes the high of the last 20 weeks, which is at least four weeks old, and closes back below it. A week later the close is lower. | 339 | 50.1% | 44.4–55.6% |
| **Quarterly Theory** ([guide](https://fibalgo.com/education/quarterly-theory?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme)) | Monday to Thursday are the four quarters of the week. Wednesday moves against Tuesday. | 19,445 | 49.9% | 49.0–51.0% |

- **Order blocks whose move broke the last swing high** held less often (22.9%) than the others (37.2%). Luck does the same (23.1% and 36.3%), because the new high is farther away.
- **Do order blocks with 4 or 5 stars hold more often?** Not that we could measure. Our TradingView indicator [ICT Order Blocks](https://fibalgo.com/library/ict-order-blocks?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=order-block-stars) ([code](https://github.com/FibAlgo/free-tradingview-indicators/blob/main/indicators/ict-order-blocks.pine)) gives every block 1 to 5 stars. `python order_block_stars.py` draws the same blocks at its default settings and waits until the stars are final. Price then came back to blocks with 4 or 5 stars 1,517 times, and a new high came before a break in 13.2% of them (luck: 11.2% to 14.9%). With 1 to 3 stars it was 15.3% of 118 (luck: 7.5% to 19.4%). Luck alone puts the difference between the two anywhere from −6.8 to +5.8 points in 95 of 100 made-up markets, so our −2.1 can't be told apart from chance. The European Central Bank's rates show no clear difference either. Only 118 cases have 1 to 3 stars, because price often came back to such a block before its stars were final, so an edge of a few points could still hide. These rates have no volume, so the volume part of the stars isn't tested. Don't compare 13.2% with the 30.4% in the table: here the block is only the body of its candle, and a strong candle has already carried the high far away. Blocks with 5 stars alone came out just below luck on the Fed's rates (9.2%, luck: 9.3% to 15.7%), but not on the European Central Bank's (13.3%). All rows: [`results/order_block_stars.txt`](results/order_block_stars.txt).
- **Does price go on after a break of structure?** `python market_structure.py` finds the breaks that our TradingView indicator [ICT Market Structure](https://fibalgo.com/library/ict-market-structure?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=market-structure) marks at its default settings: a weekly close beyond the last swing high, with 5 lower highs on each side, or 15 for the larger structure. A break in the direction of the trend is a BOS. The first one against it is a CHoCH, in the larger structure an MSS. The start of the move is the lowest price between that high and the break, and the target is as far above the close. Which one does price touch first? Of 1,027 breaks, 173 had reached neither after a year. The target came first after 58.0% of the BOS (luck: 43.2% to 56.8%), 55.0% of the CHoCH (45.0% to 55.4%), 63.6% of the larger BOS (38.7% to 61.2%) and 56.5% of the MSS (39.8% to 62.2%). In 19% of the made-up markets at least one of these four is outside its range. **Ask it the usual way and it looks far better:** after a break, price made another high before it fell below the start of the move in 92.3% of the cases. Pure luck gives 89.3% to 92.9%, because that high is so close. Weeks without a break, in the direction of the last ten weeks: 53.6% of 14,534 (luck: 47.5% to 52.4%), 56.2% before 1999 (46.4% to 53.3%) and 51.9% since then (46.6% to 53.5%). That comparison and the split at 1999 were added after the first count. [Neely, Weller and Ulrich](https://fraser.stlouisfed.org/docs/publications/frbsl_wp/2006-046.pdf) found something similar with other breakout rules on four exchange rates: 5.7% a year after costs in 1982–1990, 1.9% from 1991 to mid-2005. They compared with zero, not with a coin. All rows: [`results/market_structure.txt`](results/market_structure.txt).
- **Breaks of structure on your own chart:** `python market_structure.py chart.csv`. If your market mostly went one way, more breaks go on than on luck even if there is nothing to find. On 240 random charts that rose about 14-fold in 3,000 candles, the first row was ABOVE on 19%; without a trend, on 4%.
- **Cases** are the ones with a result. If neither end came within a year, or the data ended first, a case stays open and isn't in the table. The OTE guide counts those too, so it says 2,108 pullbacks instead of 2,014. A gap is only counted as filled or not once its 52 weeks are over. An unchanged price counts as half; on the bank rates, Turtle Soup and Quarterly Theory leave it out. For SMT, each of the two markets counts as half.
- **Compare a number only with the range next to it.** The rows ask different questions. A breaker turns price away in only a third of the cases, on pure luck too, because the far side of the block is usually closer than the last low.
- **The weekly candles are built from one rate a day,** so their high is the highest of these rates, not the real wick. On your own file the real highs and lows count. If one candle touches both ends, the case is left out. Quarterly Theory needs fixed clock times and is only counted on the central bank rates.
- **Fair value gaps were filled less often than on luck** in all nine ways we counted it on the Fed's rates: completely within 1, 4, 13, 26 and 52 weeks, only to the middle, only back to the gap, big gaps alone, and gaps whose middle candle closed above the first one. We split the years afterwards: 74.5% from 1974 to 1998 (luck: 80.2% to 85.3%) and 82.3% since 1999 (luck: 79.5% to 84.9%). We haven't tested why. Every gap counts, also when several follow one another.
- **All 61 rows** are in [`results/fed.txt`](results/fed.txt), with other horizons, 1 to 1 and 2 to 1 targets, and OTE at 70.5% and 79%. Of the 48 that aren't about fair value gaps, five lie just outside their range; luck alone would put two or three there, and in 11.5% of the made-up markets it's five or more. Price was on the reversal side one day after an SMT divergence in 52.9% of the cases (luck: 47.5% to 52.4%) and twelve weeks after a sweep in 44.8% (luck: 44.9% to 55.4%). The other three say that sweeps, SMT divergences and returns to an order block come up a little less often than on luck.
- **A second set of rates,** from the European Central Bank since 1999, puts every row of the table inside the range, filled gaps included: [`results/ecb.txt`](results/ecb.txt).
- **SMT divergence on more pairs.** Nine currencies make 36 pairs, and 18 of them usually move together (a correlation of 0.5 or more, chosen before counting). They gave 5,079 divergences. Ten days later price had turned in 50.6% of them; pure luck gives 48.2% to 51.7%. The closer two markets move, the rarer a divergence is: the other market missed 16% of the new highs and lows in EUR/USD with USD/CHF, and 35% in AUD/USD with USD/SEK. Pair by pair: [`results/smt_pairs.txt`](results/smt_pairs.txt), from `python smt_pairs.py`. The 52.9% after one day, mentioned above, didn't come back in the 16 pairs that aren't in the table: 50.5% of 4,548 cases, and pure luck gives 47.9% to 52.0% ([`results/smt_pairs_1_day.txt`](results/smt_pairs_1_day.txt)).
- **The rules were written down before the first count.** Order blocks, fair value gaps, breakers, OTE, SMT divergence and strong highs were then counted a second time from the rule in words, without looking at the code, and gave the same numbers. For Turtle Soup and Quarterly Theory on the bank rates, a formula gives the range: one coin per week, month or year turns all its cases at once.

## Does it look into the future?

A single line that uses a later candle can make any rule look good. The 76% above are an example. So every run of `smc_backtest.py` checks itself (for breaks of structure, `tests/test_market_structure.py` does it): it cuts the chart off at five points and counts again. If a case appears, disappears or changes its result because of later candles, the output says so.

A swing high counts only after the candles to its right have closed. If you change a rule, watch the look-ahead line. [LOOK-AHEAD.md](LOOK-AHEAD.md) shows with a few lines of code what a mark on the wrong candle does to a backtest.

## What this can't tell you

- **Small edges can hide.** Most ranges are 4 to 10 points wide.
- **Inverse fair value gaps, volume and combinations of setups aren't counted.** Killzones only on your own file, because the central banks publish one rate a day.
- **Being right isn't earning money.** Spreads, fees and slippage are left out.

## Others who count or code this

- [Who has tested ICT concepts?](WHO-TESTED-ICT.md) The counts by other people that have a control group, with their numbers and links.
- [smart-money-concepts](https://github.com/joshyattridge/smart-money-concepts) by joshyattridge is a Python package that finds these patterns in your data.
- [technical-analysis-vs-coin-flip](https://github.com/FibAlgo/technical-analysis-vs-coin-flip) is our count of RSI, MACD, candlestick and chart patterns with the same coin.

## Tests, data and licence

`python tests/test_rules.py` tries the rules on charts drawn by hand, `python tests/test_killzones.py` does the same with the killzones and their clocks, `python tests/test_numbers.py` counts the published numbers again, and `python tests/test_page.py` compares the page with the command line. `python tests/test_order_block_stars.py` tries the stars of our order block indicator on a chart drawn by hand and counts their published numbers again. `python tests/test_market_structure.py` tries the breaks of structure on a chart drawn by hand and counts their published numbers again.

Rates: Board of Governors of the Federal Reserve System, [Foreign Exchange Rates, H.10](https://www.federalreserve.gov/releases/h10/), and European Central Bank, euro reference rates, both up to 18 December 2026 and stored in [`data/`](data). All counts are our own calculations; neither bank has checked them. Code: [MIT](LICENSE). This project isn't affiliated with TradingView or MetaQuotes, and nothing here is trading advice.

Found a mistake, or a different result on your chart? Please open an issue.

---

Order blocks, fair value gaps, liquidity, SMT divergence, killzones: [35 free TradingView indicators](https://fibalgo.com/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme) open with a [free FibAlgo account](https://fibalgo.com/signup?plan=basic&utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=readme-signup).
