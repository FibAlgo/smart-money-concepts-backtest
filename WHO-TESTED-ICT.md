# Has anyone tested ICT concepts? The counts we found, each next to a control group

**English** · [简体中文](WHO-TESTED-ICT.zh-CN.md) · [Our own count, and the script for your chart](README.md)

<img src="charts/who-tested-ict.png" width="800" alt="Has anyone tested ICT? Yes, over 20 have. Four counts, each next to its control group. Fair value gaps filled in 20 candles: 71.8%, random candles 71.1% (PatternsWizard, 1,685,344). Order blocks held at first touch: 69.1%, random zones 68.8% (Trading Edge Journal, 11,282). Liquidity sweeps, price turned: 49.9%, fake levels 50.0% (Telonics, 23,718). SMT divergences, turned after ten days: 50.6%, coin flips 48.2–51.7% (FibAlgo, 5,079). Fixed rules only, no verdict on ICT.">

Yes. Order blocks, fair value gaps, liquidity sweeps, SMT divergence and killzones have all been counted, some of them on hundreds of thousands of cases, fair value gaps on 2.5 million. Here are the numbers, with a link to each author.

A win rate alone says little, because price comes back to almost any nearby level. So the tables only hold counts that say how much they counted and measure the same thing on a **control group**: random candles, the same zones moved elsewhere, random entries or ordinary days.

- **In most of these counts, the concept and its control group are almost the same.**
- **Some found a difference, in both directions.** Liquidity sweeps, entries at a fair value gap, the Silver Bullet and trades around the Asian range beat random entries in some tests, and so did one test of the "2022 model". In our own count, breaks of structure went on more often than on luck, mostly before 1999. Breaks of structure, SMT divergence and sweeps traded without waiting did worse than their control group in others.
- **Costs took most of the gains.** Only a few results beat their control group clearly and still made money: a sweep rule on Nasdaq futures, a reversal rule at the previous day's high and low on Dow futures, the 10:00 Silver Bullet on US indices, and going with London's break of the Asian range, which is the opposite of the ICT idea. Each one has a catch, written next to it in the tables below.
- **None of this proves that ICT can't work for anyone.** These are fixed rules. A trader who also uses judgement does something that these tables haven't measured.

Some of the authors sell trading products. So do we: TradingView indicators. [35 of them are free](https://fibalgo.com/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=who-tested).

## At a glance

| Concept | Largest count we found | What came out, next to the control group |
|---|---|---|
| [Order blocks](#order-blocks) | 646,651 by PatternsWizard, all charts together | Daily chart: 48.6% held, 1 point more than on random candles (47.6%). Against random zones of the same size, no gain: 48.9% against 49.5% |
| [Fair value gaps](#fair-value-gaps) | 2,509,700 by PatternsWizard, all charts together | Daily chart: 71.8% filled within 20 candles, against 71.1% on random candles |
| [Liquidity sweeps](#liquidity-sweeps) | 404,886 by PatternsWizard, daily chart | Price turned back after 47.5% of the sweeps. On random candles: 47.5%. Four smaller tests in the table beat their control group; only one of them made money after costs |
| [BOS and CHoCH](#break-of-structure-bos-and-change-of-character-choch) | 408,052 by PatternsWizard, daily chart | Price didn't follow the break more than on random candles. As a trade, the BOS did worse |
| [SMT divergence](#smt-divergence) | 36 tests by Trading Edge Journal, 16 of them with 2,100 to 21,000 divergences each | ES with NQ: none was better, beyond luck, than when both indices made the new high |
| [OTE and Fibonacci levels](#ote-and-fibonacci-levels) | 41,578 pullbacks by PatternsWizard | 19.8% ended near 38.2%, 50% or 61.8%, against 19.7% near levels moved at random. Three smaller counts of the OTE zone found no clear gain either |
| [Killzones and the Asian range](#killzones-and-the-asian-range) | 29,737 trades with the break and 24,811 against it, by FxBacktest | Going with London's break made 0.03R per trade, going against it lost 0.19R. Both beat random entries by a little |
| [Silver Bullet](#silver-bullet) | 27,392 trades by FxBacktest | Lost 0.11R per trade and won as often as random entries. The 10:00 trades on US indices, held to the close, made 0.11R, but that is one result out of 90 |
| [Judas swing and Power of Three](#judas-swing-and-power-of-three) | 4,841 days by Dobril Karakanchev | On 50.0% of days, price later went against the first move. Without any effect it would be about half |
| [Whole ICT models](#whole-ict-models) | 16,962 trades by stellar-research, and 23,207 setups in another test | Lost money, within luck of the control group. One test by someone else beat random entries, but lost money too |
| [Turtle Soup](#turtle-soup) | 1,107 trades by RIP Backtest | Did as well as the same orders on other days |
| Breaker and mitigation blocks, strong and weak highs, Quarterly Theory | Only [ours](README.md#what-exactly-is-counted), 899 to 19,445 cases | None can be told apart from luck |
| Premium and discount zones | Only as a filter for sweeps, by [Telonics](#liquidity-sweeps) | −0.25R per trade after costs, against −0.27R at fake levels |

**How to read the tables below**

- **Compare a number only with the control group in its own row.** Every author has his own rule for an order block, and for when a zone "held", which means that price came back and didn't break through it.
- **Within luck:** a difference this small often comes up by chance. **Beyond luck:** chance alone rarely gives it. Both are the author's own test. Where neither is written, we found no such test on the page.
- **Runs:** the same trades placed on other days, many times over. "Better than 93% of the runs, where 95% was needed" means that the author calls a rule better than luck only from 95% on.
- **An average candle** is one average true range (ATR).
- **R** is what a trade risks. −0.10R means that the average trade lost one tenth of the distance to its stop.
- **Coin-flip markets** are ours: the real price moves, with a coin deciding up or down. A range such as 27.9–31.3% holds the results of 95% of 1,000 such markets.
- **ES and NQ** are futures on the S&P 500 and the Nasdaq 100. **SPY and QQQ** are funds on the same two indices.

## Order blocks

| Who | Market and chart | How many? | Order blocks | Control group |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/order-block/) | Stocks, ETFs, indices, forex and crypto, daily, since 1970 | 646,651 with the hourly to weekly charts | 48.6% held when price first came back | Random candles: 47.6%, beyond luck. A second kind of random market: 49.8%. Random zones of the same size and distance: 49.5%, and 48.9% for the order blocks that have such a zone, within luck |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-order-blocks-work/) | ES and NQ, 5 minutes, 2010–2024 | 11,282 and 19,215 | 69.1% and 65.8% held at the first touch | Random bands of the same height, a little further from price: 68.8% and 65.8%, within luck |
| [RIP Backtest](https://ripbacktest.com/posts/order-block-fair-value-gap-strategy-eurusd/) | EUR/USD, 5 minutes, 2004–2026, order block with a fair value gap | 13,544 trades | −0.29R after costs. A stricter entry: −0.17R on 4,945 trades | The same trades on other days: better than 93% of the runs, where 95% was needed. The stricter entry: worse than 98% |
| [algolego](https://www.tradingview.com/script/yFmy3VBi-Order-Block-OB-Statistics-Real-Win-Rate-vs-Random-Levels/) | Bitcoin, EUR/USD and ES, four timeframes | 31 runs. The one shown has 1,854 | 1-hour chart: reached the target before the stop 1.7 points less often than the control group | Zones of the same size and distance with no order block: within luck |
| [Matthew David Easterby](https://www.mql5.com/en/blogs/post/783344) | 28 forex pairs, weekly zones, 2016–2026 | 1,210 trades. Another rule: 383 | −0.09R after costs. The other rule: +0.02R | Random boxes of the same size: −0.09R and −0.03R |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY, daily, since 1993 | 736 | Price rose 0.12% more over five days than it usually does. Before costs, 81.5% of 54 versions earned more than random entries, and 56% to 67% on three other funds | Against the usual five days: within luck. For the lead over random entries, the author doesn't test whether it is luck |
| [FibAlgo](README.md#what-exactly-is-counted) | Seven currency pairs with the US dollar, weekly, 1974–2026 | 2,461 | 30.4% made a new high before price fell through the block | Coin-flip markets: 27.9–31.3%, within luck |

## Fair value gaps

| Who | Market and chart | How many? | Fair value gaps | Control group |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/fair-value-gap/) | Stocks, ETFs, indices, forex and crypto, daily, since 1970 | 1,685,344. With the hourly to weekly charts: 2,509,700 | 71.8% filled within 20 candles | Random candles: 71.1%, within luck |
| [FxBacktest](https://fxbacktest.app/indicators/fair-value-gap/) | Gold, US indices, crypto and forex, 15 minutes to 4 hours, 2015–2026 | 603,054 | 82.9% filled within 50 candles | Fake zones of the same size and distance: 82.3% |
| same page, as a trade | same | 542,745 trades | −0.13R after the spread, bought or sold at the gap with a 2R target | 0.03R better than random entries: beyond luck on the 15-minute and 1-hour charts |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-fair-value-gaps-work/) | ES and NQ, 15 minutes | 30,667 and 50,723 in 2010–2026 | 70.7% and 70.8% held at the first touch in 2010–2024 | Random bands of the same height, a little further from price: 71.9% and 72.2% |
| [Alien Algorithms](https://alienalgorithms.com/guides/fair-value-gap-fill-rate) | Six markets, 1 hour | 36,072 | 63.3% filled within 10 candles | Random zones of the same size: 65.9% |
| [deltaterminal](https://www.tradingview.com/script/Vaf4hCvt-Gold-FVG-Fill-Stats/) | Gold, 5 minutes, 2023–2026 | 55,739 | 85% filled before the day closed | Zones of the same size with no gap: 84.7%, within luck |
| [Artis Bergs](https://www.mql5.com/en/blogs/post/783036) | Eight charts: forex, gold, Bitcoin, Dow | 3,155 | 60.4% held for a move of one average candle. For half of that move: 64.1% | The same zones moved up or down: 59.1%, within luck. For half of that move: 58.1% |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY, daily, since 1993, bullish gaps | 1,122 | After price came back to the gap, it rose 0.005% less over five days than it usually does. Before costs, 44.4% of 54 versions earned more than random entries | Against the usual five days: within luck |
| [FibAlgo](README.md#what-exactly-is-counted) | Seven currency pairs with the US dollar, weekly, 1974–2026 | 7,998 | 79.2% filled within a year | Coin-flip markets: 80.5–84.5%, so luck would have filled a few more. With European Central Bank rates since 1999: 83.0% against 79.8–84.8%, within luck |

- **Do large gaps fill less often than random zones of the same size?** At Alien Algorithms they do: 25.5% against 33.7% within 10 candles, for gaps taller than an average candle. At FxBacktest they don't: 72.9% against 72.3% within 50 candles, for gaps of at least half an average candle.
- **Two more:** [algolego](https://www.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/) found a difference of −0.04 points in 14 measurements on Bitcoin, EUR/USD and ES, within luck. At [Forex Tester](https://forextester.com/blog/fair-value-gap-backtest/), price came back to 81.9% of 3,703 gaps on the 1-hour chart of EUR/USD, and to 86.4% of the control levels.

## Liquidity sweeps

| Who | Market and chart | How many? | Sweeps | Control group |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/liquidity-sweep/) | Stocks, ETFs, indices, forex and crypto, daily, since 1970 | 404,886 | After 47.5%, price moved back by one average candle before any candle closed beyond the wick | Random candles: 47.5%, within luck |
| same page | Forex and crypto, 1 hour, since 2012 | 146,922 | 49.4% | Random candles: 48.7%, beyond luck, but too little to pay the costs |
| [Telonics](https://www.telonicstrading.com/research-liquidity-sweeps.html) | Seven futures markets: stock indices, gold, silver and oil, 5 minutes, 2019–2026 | 23,718 | 49.9% moved back by one average candle before moving on as far. With each of ten common confirmations, the trade lost money after costs | Fake levels at the same distance and time of day: 50.0%, within luck |
| [FxBacktest](https://fxbacktest.app/research/liquidity-grab-win-rate/) | 22 markets, 15 minutes, 2021–2026, previous day's high and low | 11,990 trades | 48.7% won after price had closed back inside, with the target as far as the stop. Without waiting for that close: 40.9% of 18,088 | Entries at fixed times in the same hours won 49.4%. After waiting: within luck. Without waiting: clearly worse, beyond luck |
| [FxBacktest](https://fxbacktest.app/liquidity-sweep-strategy/), a later test | 8 markets, 15 minutes, 2015–2026, previous day's high and low | 11,960 trades | −0.10R after the spread, with a 2R target | 0.04R better than random entries: beyond luck |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-liquidity-sweeps-work/) | NQ, 1 minute, 2010–2026, sweep of the Asian or London range, then an inverse fair value gap | 1,540 trades | −0.10R after costs | Random entries: −0.20R, beyond luck |
| [RIP Backtest](https://ripbacktest.com/posts/ict-smart-money-concepts-backtests/) | NQ, 1 and 5 minutes, 2010–2019, with a rule chosen on 2020–2026 | 3,179 trades | +$18.94 per trade before costs, +$3.18 after them. Without the 10 best trades it lost money | Better than all 500 runs of the same trades on other days: beyond luck. The only one of his 17 ICT versions to manage that |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY, daily, since 1993, sweeps of a recent low | 547 | Price rose 0.12% more over five days than it usually does. Before costs, three of nine versions earned more than random entries | Against the usual five days: within luck |
| [FibAlgo](README.md#what-exactly-is-counted) | Nine currency pairs with the US dollar, weekly, 1974–2026 | 502 | 47.1% had turned four weeks later | Coin-flip markets: 45.1–54.8%, within luck |

**Does the previous day's high or low hold?** Overall, not clearly more often than other levels or a coin flip, in four counts. In one of them it broke more often.

- **[FxBacktest](https://fxbacktest.app/indicators/previous-day-high-low/):** on 21,444 touches in eight markets, the day closed back inside in 49.7% of the cases, against 50.0% for a fake level at the same distance.
- **[FibAlgo](https://github.com/FibAlgo/free-tradingview-indicators#previous-day-and-week-high-low-outcome-record):** on gold, from June 2025 to December 2026, price went above the previous day's high on 203 days and closed back at or below it on 100 of them. Flip a coin 203 times and you usually get 88 to 115 heads. In the stretch when gold was rising, it closed back on 46 of 116 such days, fewer than a coin usually gives; in the stretch when it was falling, on 54 of 87, more than a coin usually gives. For the previous day's low and last week's high and low together, price was back inside at the close of the day or week 134 times out of 266.
- **[Whitman Trading](https://whitmantrading.com/how-to/spot-liquidity-on-a-chart/):** on the daily charts of SPY, QQQ and IWM, price closed back inside in 41.4% of the 11,805 days on which it had passed the high, and in 47.4% of 10,062 for the low. Random lines: 40.9% and 47.3%.
- **[Telonics](https://www.telonicstrading.com/research-liquidity-sweeps.html):** at 13,587 first touches in seven futures markets, price ran through the level by one average candle, before bouncing as far, in 56.0% of the cases. Fake levels: 50.1%, beyond luck. Trading that break still lost money after costs.
- **A rule that made money:** a reversal rule on Dow futures made $89 per trade after costs in 536 trades and beat 99.8% of the runs, but its profit in 2020–2023 was too weak for the author to rule out luck ([RIP Backtest](https://ripbacktest.com/posts/previous-day-high-low-strategy-ym/)).

## Break of structure (BOS) and change of character (CHoCH)

| Who | Market and chart | How many? | After the break | Control group |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/ict-trading/) | Stocks, ETFs, indices, forex and crypto, daily, since 1970 | 206,803 BOS | Over 20 days, price moved 0.35% against the break, after taking out the market's own trend. As a trade: 0.00R | Random candles: 0.07% against it, within luck. As a trade: +0.05R, so the real break did worse, beyond luck |
| same page | same | 201,249 CHoCH | 0.01% with the break | Random candles: 0.01%, within luck |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/is-ict-trading-profitable/) | ES and NQ, 2 to 60 minutes | 52 settings, number of trades not given | −1.22 ticks per trade | Random entries: +1.86 ticks |
| [Nikita Volkov](https://github.com/NikitaVolkov811/smart-money-experiment) | Bitcoin, Ethereum and Solana, 1 hour, one year | 852 trades | −0.11% per trade after fees | Random entries with the same stops: the same, within luck |
| [FibAlgo](README.md#what-exactly-is-counted) | Seven currency pairs with the US dollar, weekly, 1974–2026 | 1,027 BOS, CHoCH and MSS, 854 of them decided within a year | In 57.5%, price reached a target as far away as the start of the move before it was back at that start. Since 1999: 55.0% | Coin-flip markets: 45.2–54.7%, beyond luck. Since 1999: 43.9–56.6%, within luck. With European Central Bank rates since 1999: 53.5% against 44.0–56.5%, within luck |

Volkov also tried an entry without waiting for a pullback, on three other coins. It made 0.23% per trade after fees. On data from the year before, it made almost nothing.

## SMT divergence

| Who | Market and chart | How many? | SMT divergence | Control group |
|---|---|---:|---|---|
| [Trading Edge Journal](https://tradingedgejournal.com/blog/smt-divergence-es-nq/) | ES with NQ, 1 to 15 minutes and session levels, 4,127 trading days | 36 tests. The 16 at swing highs and lows have 2,100 to 21,000 divergences each | Trading the reversal lost money after costs in all 16 | Both indices made the new high: none of the 36 did better beyond luck, and 12 of the 16 did worse |
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/780472) | Gold with silver, 1 hour to daily, since 2014 | 108 tests | Price moved 0.04% further in the expected direction than in the control group | Breakouts in which both made the new high: none of the 108 tests was beyond luck |
| same page | Bitcoin with Ethereum, 1 hour to daily, 2018–2026 | 108 tests | 0.01% less far. The best one, bearish on the 4-hour chart, was right in 54.6% of 861 cases | Same comparison: 9 of the 108 tests were beyond luck, and luck alone gives about 5. Seven of the 9 were bearish on the 4-hour chart |
| [tradingat50](https://tradingat50.com/strategies/smt-divergence-fair-pricing/) | SPY with QQQ, 1 minute, 2017–2026, morning range | 1,424 trades | −0.16R | 2,351 trades in which both broke the level: −0.03R, so the divergence did worse, beyond luck |
| [FibAlgo](README.md#what-exactly-is-counted) | 18 combinations of dollar rates that usually move together, such as EUR/USD with GBP/USD, daily, the oldest since 1974 | 5,079 | 50.6% had turned ten days after the high or low was confirmed | Coin-flip markets: 48.2–51.7%, within luck |

## OTE and Fibonacci levels

| Who | Market and chart | How many? | Fibonacci levels | Control group |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/fibonacci-retracement/) | 96 markets, daily | 41,578 pullbacks that ended before the start of the move | 19.8% ended within 2.5 points of 38.2%, 50% or 61.8% | The same levels moved at random: 19.7%, within luck |
| same page | Indices, forex and crypto, daily | 13,446 swings | Price bounced at 51.5% of first touches, all five levels from 23.6% to 78.6% together | Random levels on the same swings: 51.3%, within luck |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY, daily, since 1993, pullbacks of 61.8% to 78.6% | 206 | Over five days, price rose 0.03% less than it usually does | Against the usual five days: within luck. None of 18 versions earned more than random entries |
| [Backtestle](https://www.backtestle.com/en/veri/strateji/ict-ote) | EUR/USD, 15 minutes, 2016–2026, entry at 70.5% after a sweep and a break of structure | 308 trades | −0.17R after costs | Random direction at the same moments: −0.22R. The rule beat 66% of 50 such runs |
| [FibAlgo](README.md#what-exactly-is-counted) | Seven currency pairs with the US dollar, weekly, 1974–2026, pullbacks of 62% | 2,014 | 32.6% made a new high before price fell below the start of the move | Coin-flip markets: 29.9–33.9%, within luck |

## Killzones and the Asian range

The idea: London breaks out of the Asian range, takes the stops there, and price turns back.

| Who | Market and chart | How many? | London and the Asian range | Control group |
|---|---|---:|---|---|
| [FxBacktest](https://fxbacktest.app/asian-range-breakout/) | 7 forex pairs and gold, 15 minutes, 2010–2026 | 24,811 trades against the break | −0.19R after the spread, +0.01R before it, with a 1R target | 0.03R better than random entries: beyond luck |
| same page | same | 29,737 trades with the break | +0.03R after the spread, held to 16:00 London time. Since 2018: +0.01R | 0.04R better than random entries: beyond luck |
| [RIP Backtest](https://ripbacktest.com/posts/asian-range-breakout-strategy-gold/) | Gold, 1 minute, with the break | 3,846 days | +0.01R after costs with a 1R target, +0.04R held to 16:00 London time. No profit in the first six years | Better than all 500 runs of the same trades on other days: beyond luck |
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/778873) | Gold, 1 hour, 2008–2026 | 2,026 days with a break above, 1,761 below | New York then went the other way on 48.9% and 50.0% of them | Without any effect it would be about half: on 50.3% of all days, the rest of the day went up |
| FibAlgo, with [our open-source indicator](https://github.com/FibAlgo/free-tradingview-indicators/blob/main/indicators/ict-session-killzones-sweep-outcome-record.pine) | Gold, 1 hour, about four years up to 24 December 2026 | 805 sweeps of one side | Price was back inside at the end of the London killzone in 38% | The same count at three other times of the day: 39%, 48% and 38% |
| same | EUR/USD | 745 | 36% | 28%, 42% and 37% |
| same | GBP/USD | 712 | 28% | 32%, 46% and 35% |

The [script in this repository](README.md#london-sweeps-asia-does-price-come-back) counts this on your own chart, next to coin flips.

## Silver Bullet

Trades at a fair value gap in one of three hours. The best known is 10:00 to 11:00 New York time.

| Who | Market and chart | How many? | Silver Bullet | Control group |
|---|---|---:|---|---|
| [FxBacktest](https://fxbacktest.app/ict-silver-bullet/) | Nasdaq 100, S&P 500, gold, EUR/USD and GBP/USD, 5 minutes, 2015–2026 | 27,392 trades | With a 2R target, 0.00R before the spread and −0.11R after it | With the target as far as the stop, 49% won, as with random entries |
| same page, the best result | Nasdaq 100 and S&P 500, 10:00 trades held to the close | 3,445 trades | +0.11R after the spread. With a sweep first, it was −0.04R | 0.16R better than random entries. The profit is one result out of 90, and too small to rule out luck among so many, says the author |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/ict-silver-bullet-backtest/) | ES and NQ, 1 minute, 2010–2024 | 12 tests, 1,703 to 3,611 trades each | All 12 lost after costs | With a 1R target, 5 of 6 lost 0.02R to 0.06R less than random entries. With a 2R target, none did better |
| [RIP Backtest](https://ripbacktest.com/posts/ict-silver-bullet-strategy-es/) | ES, 5 minutes, 2020–2026 | Four versions, 569 to 673 trades each | From −$16 to +$14 per trade after costs | The same trades on other days: the best version beat 94% of the runs, where 95% was needed |

## Judas swing and Power of Three

The Judas swing is a false first move of the day. In the Power of Three, also called AMD, Asia builds a range, London breaks it falsely, and New York makes the real move.

| Who | Market and chart | How many? | The rule | Control group |
|---|---|---:|---|---|
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/778873) | Gold, 1 hour, 2008–2026 | 4,841 days | On 50.0%, the rest of the day went against the first move after midnight in New York | Without any effect it would be about half: on 50.3% of all days, the rest of the day went up |
| [RIP Backtest](https://ripbacktest.com/posts/ict-smart-money-concepts-backtests/) | NQ, 1 and 5 minutes, 2020–2026 | Four versions, 485 to 656 trades each | From −$118.93 to +$13.06 per trade after costs | The same trades on other days: the best version beat 52% of the runs, the two New York versions 2% and 6% |
| [Veer Taylor](https://arxiv.org/abs/2610.35887), a preprint | NQ, 15 minutes, 2022–2026 | 484 days with a signal | Right on 62% to 71% of them when the signal agreed with the daily trend, on 25% to 30% when it didn't | The daily trend itself: the author saw no information in the signal beyond that trend |

## Whole ICT models

A sweep, then a shift in structure, then an entry in the fair value gap, often called the 2022 model.

| Who | Market and chart | How many? | The model | Control group |
|---|---|---:|---|---|
| [stellar-research](https://github.com/stellar-research/strategy-autopsy/blob/main/registry/ict-01-mentorship-model.md) | ES and NQ, 1 minute, since 2010 | 6,424 and 10,538 trades | −0.18R and −0.24R after costs | 0.06R and 0.02R better than the same trades in the opposite direction: within luck |
| [the same author, another test](https://github.com/stellar-research/strategy-autopsy/blob/main/registry/ict-02-pick-best-levels.md) | ES and NQ, 1 minute, since 2010 | 8,597 and 14,610 setups | The best of nine entries and exits at each setup, picked afterwards | The same picks at random levels: a difference of 0.004R and 0.000R, within luck |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/is-ict-trading-profitable/) | ES, 5 minutes, 2024–2026 | 2,002 signals, 72% of them filled | −0.19R after costs | Random entries: −0.37R, beyond luck |
| [Samvrat Gowda](https://github.com/samvratgowda/SMC-vs-Baselines) | Micro futures on the S&P 500, 1 minute, 2021–2026 | 355 trades | −0.08R after costs | Random entries: −0.08R, within luck |
| [tradingat50](https://tradingat50.com/strategies/ict-order-blocks/) | SPY and QQQ since 2023, gold since 2016, 1 and 5 minutes | About 850, 850 and 2,486 days | Better than the control group in 37% of the settings on SPY, 29% on QQQ and 60% on gold | The same rules on 20 sets of levels moved at random. On gold, no lead was left without 2026 |

## Turtle Soup

| Who | Market and chart | How many? | Turtle Soup | Control group |
|---|---|---:|---|---|
| [RIP Backtest](https://ripbacktest.com/posts/turtle-soup-trading-strategy-es-futures/) | ES, daily setups, 2010–2026 | 1,107 trades in four versions | Buying failed new lows made money, selling failed new highs lost it | The same orders on other days: the four versions beat 52% to 84% of the runs, where 95% was needed |
| [FibAlgo](README.md#what-exactly-is-counted) | Nine currency pairs with the US dollar, weekly, 1974–2026 | 339 | 50.1% had turned a week later | Coin-flip markets: 44.4–55.6%, within luck |

## Many concepts on 496 stocks

[Harsha Tangirala](https://github.com/harshatangirala/smc-ict-research) tested 44 buy and sell signals on stocks of the S&P 500, daily, 2010–2026: order blocks, fair value gaps, sweeps, BOS, CHoCH, displacement and others, 2,037,750 trades in all. Ten days later, none had beaten random entries in the same stocks. Without that comparison, 38 of the 44 looked good, because the stocks were rising anyway.

## Without a number of cases

- [Nambou SMT Odds](https://www.tradingview.com/script/Rsj5z8b1-Nambou-SMT-Odds-Do-SMT-Divergences-Really-Reverse/) compares SMT divergences with ordinary swings on your own chart. On about three years of 1-hour data, price turned after 56% of the divergences and 54% of the ordinary swings.
- [ICT Killzones vs Every Other Window](https://www.tradingview.com/script/UQvBoOP0-ICT-Killzones-vs-Every-Other-Window-Where-Do-They-Rank/) ranks each killzone among all windows of the same length, also on your own chart.
- [Shepherd Mahadzva](https://doi.org/10.2139/ssrn.7430998), a preprint on four forex pairs: when his test had to choose what follows a sweep, it chose "price keeps going" over "price turns" in 65 of 66 cases. We have read only the summary.

## How we made this list

We searched the web, GitHub, TradingView and MQL5, and took all numbers from the linked pages on 24 December 2026. We haven't repeated other people's counts, and there are surely more of them than we found.

**Do you know another count with a control group, or is a number here wrong?** Please [open an issue](https://github.com/FibAlgo/smart-money-concepts-backtest/issues).

Nothing here is trading advice.
