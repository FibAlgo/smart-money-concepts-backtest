# ICT 有人回测过吗？我们找到的统计，旁边都有对照组

[English](WHO-TESTED-ICT.md) · **简体中文** · [我们自己的统计，和测你自己 K 线的脚本](README.zh-CN.md)

<img src="charts/who-tested-ict.zh-CN.png" width="800" alt="ICT 有人回测过吗？有，20 多个人和团队测过。这是其中四份结果，每份旁边都有对照组。FVG 在 20 根 K 线内回补：71.8%，随机 K 线 71.1%（PatternsWizard，1,685,344 个）。订单块首次触及时守住：69.1%，随机区域 68.8%（Trading Edge Journal，11,282 个）。流动性扫荡后价格反转：49.9%，普通价位 50.0%（Telonics，23,718 次）。SMT 背离，十天后反转：50.6%，抛硬币 48.2–51.7%（FibAlgo，5,079 次）。只测了固定规则，不等于 ICT 没用。">

有。订单块、公允价值缺口（FVG）、流动性扫荡、SMT 背离、Killzone，都有人统计过，有的样本多达几十万次，FVG 更有 250 万个。下面是这些数字，每一项都附上原作者的链接。

只看胜率说明不了什么，因为价格本来就经常回到附近的价位。所以表格里只收这样的统计：写明了统计多少次，并且用同样的方法统计了一个**对照组**，比如随机 K 线、挪到别处的同样区域、随机入场，或者普通的日子。

- **多数统计里，ICT 概念和对照组几乎一样。**
- **也有统计找到了差别，好的坏的都有。** 流动性扫荡、在 FVG 入场、银弹和围绕亚盘区间的交易，在一些测试里比随机入场好，“2022 模型”也有一项。我们自己统计的结构突破也高于运气范围，不过主要是 1999 年以前。结构突破、SMT 背离，还有不等价格收回就做的扫荡，在另一些测试里反而不如对照组。
- **好出来的部分，大多被交易成本吃掉了。** 明显好过对照组、扣掉成本还赚钱的，只有几项：纳指期货上的一个扫荡规则，道指期货上在前日高低点做反转的一个规则，美股指数上 10:00 的银弹，还有伦敦盘突破亚盘区间后顺着突破做，而这正好和 ICT 的思路相反。每一项都有保留，写在下面的表格里。
- **这不能证明 ICT 对谁都没用。** 这里测的都是固定规则。交易者自己的临场判断，这些表格没有测过。

有些作者在卖和交易有关的产品，我们也是：我们做 TradingView 指标，有收费的，也有 [35 个免费的](https://fibalgo.com/zh/library?utm_source=github&utm_medium=referral&utm_campaign=smart-money-concepts-backtest&utm_content=who-tested-zh)。

## 一眼看完

| 概念 | 我们找到的最大样本 | 结果，和对照组放在一起 |
|---|---|---|
| [订单块](#订单块) | PatternsWizard，各周期一共 646,651 个 | 日线：48.6% 守住了，比随机 K 线（47.6%）多 1 个百分点。但和同样大小的随机区域比，没有更好：48.9% 对 49.5% |
| [公允价值缺口（FVG）](#公允价值缺口) | PatternsWizard，各周期一共 2,509,700 个 | 日线：20 根 K 线内回补 71.8%，随机 K 线 71.1% |
| [流动性扫荡](#流动性扫荡) | PatternsWizard，日线 404,886 次 | 反转的占 47.5%，随机 K 线也是 47.5%。表格里另有四项较小的测试比对照组好，其中只有一项扣掉成本后还赚钱 |
| [结构突破 BOS 和 CHoCH](#结构突破) | PatternsWizard，日线 408,052 次 | 突破之后，价格并没有比随机 K 线更顺着突破方向走。当作交易来测，BOS 还更差 |
| [SMT 背离](#smt-背离) | Trading Edge Journal，36 项测试，其中 16 项每项有 2,100 到 21,000 次背离 | ES 和 NQ：没有一项明显好过两个指数同时创新高的时候 |
| [OTE 和斐波那契回撤位](#ote-和斐波那契回撤位) | PatternsWizard，41,578 次回撤 | 19.8% 停在 38.2%、50% 或 61.8% 附近，把这些位置随机挪动后是 19.7%。另外三项较小的 OTE 统计，也没有明显更好 |
| [Killzone 和亚盘区间](#killzone-和亚盘区间) | FxBacktest，顺着突破做 29,737 笔，反着做 24,811 笔 | 顺着伦敦的突破做，每笔赚 0.03R；反着做，每笔亏 0.19R。两种都比随机入场略好 |
| [银弹（Silver Bullet）](#银弹) | FxBacktest，27,392 笔交易 | 每笔亏 0.11R，胜率和随机入场一样。美股指数上 10:00 的交易持有到收盘，每笔赚 0.11R，但这是 90 个结果里的一个 |
| [犹大摆动和 PO3](#犹大摆动和-po3) | Dobril Karakanchev，4,841 天 | 后来走势和第一波相反的日子，占 50.0%。就算没有任何规律，也会是一半左右 |
| [完整的 ICT 模型](#完整的-ict-模型) | stellar-research，16,962 笔交易，另一项测试有 23,207 次机会 | 亏损，和对照组的差别在运气范围内。别人的一项测试比随机入场好，但也亏 |
| [海龟汤](#海龟汤) | RIP Backtest，1,107 笔交易 | 和把同样的挂单换到别的日子差不多 |
| 突破块、缓解块、强弱高低点、季度理论 | 只有[我们自己的](README.zh-CN.md#每个概念是怎么统计的)，899 到 19,445 次 | 都分不清是规则有用，还是运气 |
| 溢价区和折价区（premium / discount） | 只有 [Telonics](#流动性扫荡) 把它当作扫荡的过滤条件测过 | 扣掉成本后每笔 −0.25R，在对照价位上是 −0.27R |

**下面的表格怎么看**

- **每个数字只和同一行的对照组比。** 什么算订单块、什么算“守住”，每个作者的规则都不一样。“守住”大致是说，价格回来了，但没有穿过这个区域。
- **运气范围内：** 差别很小，光靠运气也常常会出现。**超出运气范围：** 光靠运气很难出现。这两种说法都来自原作者自己的检验。没有写的，就是我们在原文里没有看到这种检验。
- **把同样的交易随机换到别的日子：** 这样重复很多次，看真实的结果胜过其中多少。“比 93% 的结果好，及格线是 95%”是说，作者认为胜过 95% 以上才不像运气。
- **一根普通 K 线的幅度**，指平均真实波幅（ATR）。
- **R** 是一笔交易承担的风险。−0.10R 是说，平均每笔亏掉止损金额的十分之一。
- **随机行情** 是我们自己统计时用的：照搬真实的波动幅度，涨跌由抛硬币决定。写成 27.9%–31.3% 这样的范围，是说 1,000 个随机行情里，有 95% 的结果落在里面。
- **ES 和 NQ** 是标普 500 和纳斯达克 100 的期货，**SPY 和 QQQ** 是同样两个指数的 ETF。

## 订单块

| 谁统计的 | 品种和周期 | 多少次 | 订单块 | 对照组 |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/order-block/) | 股票、ETF、指数、外汇、加密货币，日线，最早从 1970 年起 | 加上 1 小时到周线，一共 646,651 个 | 价格第一次回来时，48.6% 守住了 | 随机 K 线 47.6%，超出运气范围。换一种随机行情，是 49.8%。再和同样大小、同样距离的随机区域比：有这种对照的订单块 48.9%，随机区域 49.5%，运气范围内 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-order-blocks-work/) | ES 和 NQ，5 分钟，2010–2024 | 11,282 和 19,215 个 | 第一次碰到时，69.1% 和 65.8% 守住了 | 同样高度、离价格稍远一点的随机区域：68.8% 和 65.8%，运气范围内 |
| [RIP Backtest](https://ripbacktest.com/posts/order-block-fair-value-gap-strategy-eurusd/) | EUR/USD，5 分钟，2004–2026，订单块加 FVG | 13,544 笔 | 扣掉成本后 −0.29R。更严格的入场：4,945 笔，−0.17R | 把同样的交易随机换到别的日子：比 93% 的结果好，及格线是 95%。更严格的入场，比 98% 的结果差 |
| [algolego](https://www.tradingview.com/script/yFmy3VBi-Order-Block-OB-Statistics-Real-Win-Rate-vs-Random-Levels/) | 比特币、EUR/USD、ES，四个周期 | 31 次测试，页面上展示的那次有 1,854 个 | 1 小时图：先打到目标、而不是先打到止损的比例，比对照组低 1.7 个百分点 | 同样大小、同样距离、但没有订单块的区域，运气范围内 |
| [Matthew David Easterby](https://www.mql5.com/en/blogs/post/783344) | 28 个外汇货币对，周线区域，2016–2026 | 1,210 笔。另一种规则 383 笔 | 扣掉成本后 −0.09R。另一种规则 +0.02R | 同样大小的随机区域：−0.09R 和 −0.03R |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY，日线，1993 年起 | 736 次 | 之后五天，比平时多涨 0.12%。不算成本，54 个版本里有 81.5% 赚得比随机入场多，另外三只 ETF 上是 56% 到 67% | 和平时的五天比，运气范围内。比随机入场好的那部分，作者没有检验是不是运气 |
| [FibAlgo（我们）](README.zh-CN.md#订单块order-block) | 七个美元货币对，周线，1974–2026 | 2,461 次 | 30.4% 在跌破订单块之前，先创了新高 | 随机行情 27.9%–31.3%，运气范围内 |

## 公允价值缺口

| 谁统计的 | 品种和周期 | 多少个 | 公允价值缺口（FVG） | 对照组 |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/fair-value-gap/) | 股票、ETF、指数、外汇、加密货币，日线，最早从 1970 年起 | 1,685,344。加上 1 小时到周线，一共 2,509,700 | 20 根 K 线内完全回补 71.8% | 随机 K 线 71.1%，运气范围内 |
| [FxBacktest](https://fxbacktest.app/indicators/fair-value-gap/) | 黄金、美股指数、加密货币、外汇，15 分钟到 4 小时，2015–2026 | 603,054 | 50 根 K 线内完全回补 82.9% | 同样大小、同样距离的随机区域 82.3% |
| 同一页，当作交易来测 | 同上 | 542,745 笔 | 在缺口边上入场，目标 2R，扣掉点差后 −0.13R | 比随机入场好 0.03R，在 15 分钟和 1 小时图上超出运气范围 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-fair-value-gaps-work/) | ES 和 NQ，15 分钟 | 2010–2026 年：30,667 和 50,723 | 2010–2024 年：第一次碰到时，70.7% 和 70.8% 守住了 | 同样高度、离价格稍远一点的随机区域：71.9% 和 72.2% |
| [Alien Algorithms](https://alienalgorithms.com/guides/fair-value-gap-fill-rate) | 六个品种，1 小时 | 36,072 | 10 根 K 线内完全回补 63.3% | 同样大小的随机区域 65.9% |
| [deltaterminal](https://www.tradingview.com/script/Vaf4hCvt-Gold-FVG-Fill-Stats/) | 黄金，5 分钟，2023–2026 | 55,739 | 当天收盘前完全回补 85% | 没有缺口的同样大小区域 84.7%，运气范围内 |
| [Artis Bergs](https://www.mql5.com/en/blogs/post/783036) | 八张图：外汇、黄金、比特币、道指 | 3,155 | 守住并走出一根普通 K 线的幅度：60.4%。只要求走出半根：64.1% | 把同样的区域往上、往下挪：59.1%，运气范围内。只要求走出半根：58.1% |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY，日线，1993 年起，看涨缺口 | 1,122 | 价格回到缺口后的五天，比平时少涨 0.005%。不算成本，54 个版本里有 44.4% 赚得比随机入场多 | 和平时的五天比，运气范围内 |
| [FibAlgo（我们）](README.zh-CN.md#每个概念是怎么统计的) | 七个美元货币对，周线，1974–2026 | 7,998 | 一年内完全回补 79.2% | 随机行情 80.5%–84.5%，也就是说，纯靠运气还会多回补一点。换成欧洲央行 1999 年以来的汇率，是 83.0%，随机行情 79.8%–84.8%，运气范围内 |

- **大缺口是不是比同样大小的随机区域更难回补？** Alien Algorithms 的结果是更难：高度超过一根普通 K 线的缺口，10 根 K 线内回补 25.5%，随机区域 33.7%。FxBacktest 的结果是一样：高度至少半根普通 K 线的缺口，50 根 K 线内回补 72.9%，随机区域 72.3%。
- **还有两项：** [algolego](https://www.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/) 在比特币、EUR/USD 和 ES 上做了 14 次测量，差别是 −0.04 个百分点，运气范围内。[Forex Tester](https://forextester.com/blog/fair-value-gap-backtest/) 统计了 EUR/USD 1 小时图上的 3,703 个缺口，价格回到缺口的占 81.9%，回到对照价位的占 86.4%。

## 流动性扫荡

| 谁统计的 | 品种和周期 | 多少次 | 扫荡之后 | 对照组 |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/liquidity-sweep/) | 股票、ETF、指数、外汇、加密货币，日线，最早从 1970 年起 | 404,886 | 47.5% 的扫荡之后，价格往回走出一根普通 K 线的幅度，期间没有一根 K 线收在扫荡那根的影线之外 | 随机 K 线 47.5%，运气范围内 |
| 同一页 | 外汇和加密货币，1 小时，2012 年起 | 146,922 | 49.4% | 随机 K 线 48.7%，超出运气范围，但差别太小，不够付成本 |
| [Telonics](https://www.telonicstrading.com/research-liquidity-sweeps.html) | 七个期货品种：股指、黄金、白银、原油，5 分钟，2019–2026 | 23,718 | 49.9% 先往回走出一根普通 K 线的幅度，而不是先往前走这么远。加上十种常见的确认条件，每一种扣掉成本后都亏 | 同样距离、同样时间的对照价位：50.0%，运气范围内 |
| [FxBacktest](https://fxbacktest.app/research/liquidity-grab-win-rate/) | 22 个品种，15 分钟，2021–2026，前日高低点 | 11,990 笔 | 等价格收回来再入场，目标和止损一样远，赢 48.7%。不等收回来就入场：18,088 笔，赢 40.9% | 在同样的时段里按固定间隔入场，赢 49.4%。等收回来的：运气范围内。不等的：明显更差，超出运气范围 |
| [FxBacktest](https://fxbacktest.app/liquidity-sweep-strategy/) 后来的另一项测试 | 8 个品种，15 分钟，2015–2026，前日高低点 | 11,960 笔 | 目标 2R，扣掉点差后 −0.10R | 比随机入场好 0.04R，超出运气范围 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/do-liquidity-sweeps-work/) | NQ，1 分钟，2010–2026，先扫亚盘或伦敦区间，再等反转缺口（IFVG） | 1,540 笔 | 扣掉成本后 −0.10R | 随机入场 −0.20R，超出运气范围 |
| [RIP Backtest](https://ripbacktest.com/posts/ict-smart-money-concepts-backtests/) | NQ，1 分钟和 5 分钟，先用 2020–2026 年的数据选出规则，再用 2010–2019 年的数据检验 | 3,179 笔 | 每笔扣成本前赚 18.94 美元，扣完剩 3.18 美元。去掉最好的 10 笔，就是亏的 | 把同样的交易随机换到别的日子，重复 500 次，它比这 500 次都好，超出运气范围。作者测的 17 个 ICT 版本里，只有这一个做到 |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY，日线，1993 年起，扫近期低点 | 547 | 之后五天，比平时多涨 0.12%。不算成本，9 个版本里有 3 个赚得比随机入场多 | 和平时的五天比，运气范围内 |
| [FibAlgo（我们）](README.zh-CN.md#流动性扫荡liquidity-sweep) | 九个美元货币对，周线，1974–2026 | 502 | 四周后反转的占 47.1% | 随机行情 45.1%–54.8%，运气范围内 |

**前日高低点守得住吗？** 四项统计里，总体上都没有比别的价位或抛硬币的结果明显更好，其中一项还更容易被突破。

- **[FxBacktest](https://fxbacktest.app/indicators/previous-day-high-low/)：** 8 个品种一共碰到 21,444 次，当天收盘又收回里面的占 49.7%；同样距离的对照价位，占 50.0%。
- **[FibAlgo（我们）](https://github.com/FibAlgo/free-tradingview-indicators/blob/main/README.zh-CN.md#previous-day-and-week-high-low-outcome-record昨日上周高低点记录)：** 黄金，2025 年 6 月到 2026 年 12 月，价格越过前日高点的有 203 天，其中 100 天收盘又收回来了（收在高点或更低）。抛 203 次硬币，正面通常出现 88 到 115 次。金价上涨的阶段，越过高点的 116 天里有 46 天收回来，比抛硬币通常的次数少；下跌的阶段，87 天里有 54 天，比抛硬币通常的次数多。前日低点和上周高低点合起来，价格越过 266 次，到当天或当周收盘时收回来 134 次。
- **[Whitman Trading](https://whitmantrading.com/how-to/spot-liquidity-on-a-chart/)：** SPY、QQQ 和 IWM 的日线上，越过前日高点的 11,805 天里，收盘又收回来的占 41.4%；越过前日低点的 10,062 天里占 47.4%。随机画的线是 40.9% 和 47.3%。
- **[Telonics](https://www.telonicstrading.com/research-liquidity-sweeps.html)：** 七个期货品种上，第一次碰到前日高低点一共 13,587 次，其中 56.0% 先往前穿过一根普通 K 线的幅度，而不是先反弹这么远。对照价位是 50.1%，超出运气范围。但顺着突破去做，扣掉成本后还是亏的。
- **一个赚钱的规则：** 道指期货上的一个反转规则，536 笔交易扣掉成本后每笔赚 89 美元，比换到别的日子的结果里 99.8% 都好，但 2020–2023 年赚得太少，作者认为还不能排除运气（[RIP Backtest](https://ripbacktest.com/posts/previous-day-high-low-strategy-ym/)）。

## 结构突破

BOS 是顺着趋势突破前高或前低，CHoCH 是第一次反着趋势突破。

| 谁统计的 | 品种和周期 | 多少次 | 突破之后 | 对照组 |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/ict-trading/) | 股票、ETF、指数、外汇、加密货币，日线，最早从 1970 年起 | 206,803 次 BOS | 去掉市场本身的趋势后，20 天里平均朝突破的反方向走了 0.35%。当作交易来测：0.00R | 随机 K 线朝反方向走了 0.07%，运气范围内。当作交易来测：+0.05R，真实的突破更差，超出运气范围 |
| 同一页 | 同上 | 201,249 次 CHoCH | 顺着突破方向走了 0.01% | 随机 K 线也是 0.01%，运气范围内 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/is-ict-trading-profitable/) | ES 和 NQ，2 到 60 分钟 | 52 种参数组合，没写交易笔数 | 每笔 −1.22 跳（tick） | 随机入场每笔 +1.86 跳 |
| [Nikita Volkov](https://github.com/NikitaVolkov811/smart-money-experiment) | 比特币、以太坊、Solana，1 小时，一年 | 852 笔 | 扣掉手续费后每笔 −0.11% | 止损相同的随机入场，结果一样，运气范围内 |
| [FibAlgo](README.zh-CN.md#结构突破boschochmss) | 七个美元货币对，周线，1974–2026 | 1,027 次 BOS、CHoCH 和 MSS，其中 854 次一年内有结果 | 57.5% 先到了突破方向上同样远的目标，而不是先回到起点。1999 年以后是 55.0% | 随机行情 45.2%–54.7%，超出运气范围。1999 年以后 43.9%–56.6%，运气范围内。换成欧洲央行 1999 年以来的汇率，是 53.5%，随机行情 44.0%–56.5%，运气范围内 |

Volkov 还试过不等回踩、突破就进场，用的是另外三个币。扣掉手续费后每笔赚 0.23%，但换到前一年的数据，几乎不赚。

## SMT 背离

| 谁统计的 | 品种和周期 | 多少次 | SMT 背离 | 对照组 |
|---|---|---:|---|---|
| [Trading Edge Journal](https://tradingedgejournal.com/blog/smt-divergence-es-nq/) | ES 和 NQ 比，1 到 15 分钟，加上各时段的高低点，4,127 个交易日 | 36 项测试。其中 16 项看波段高低点，每项有 2,100 到 21,000 次背离 | 按反转来做，这 16 项扣掉成本后全亏 | 两个指数同时创新高：36 项里没有一项明显更好，16 项里有 12 项更差 |
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/780472) | 黄金和白银比，1 小时到日线，2014 年起 | 108 项测试 | 背离之后，价格朝预期方向走的幅度，平均比对照组多 0.04% | 两个品种同时创新高的突破：108 项里没有一项超出运气范围 |
| 同一页 | 比特币和以太坊比，1 小时到日线，2018–2026 | 108 项测试 | 平均比对照组少 0.01%。最好的一项是 4 小时图上的看跌背离，861 次里对了 54.6% | 对照方法同上：108 项里有 9 项超出运气范围，单凭运气也会有 5 项左右。这 9 项里有 7 项是 4 小时图上的看跌背离 |
| [tradingat50](https://tradingat50.com/strategies/smt-divergence-fair-pricing/) | SPY 和 QQQ 比，1 分钟，2017–2026，早盘区间 | 1,424 笔 | −0.16R | 两个都突破的 2,351 笔：−0.03R。有背离的反而更差，超出运气范围 |
| [FibAlgo（我们）](README.zh-CN.md#smt-背离smt-divergence) | 18 组平时走势相近的美元汇率，比如 EUR/USD 和 GBP/USD，日线，最早从 1974 年起 | 5,079 次 | 高低点确认十天后，反转的占 50.6% | 随机行情 48.2%–51.7%，运气范围内 |

## OTE 和斐波那契回撤位

| 谁统计的 | 品种和周期 | 多少次 | 斐波那契回撤位 | 对照组 |
|---|---|---:|---|---|
| [PatternsWizard](https://patternswizard.com/fibonacci-retracement/) | 96 个品种，日线 | 41,578 次没有跌破起点的回撤 | 19.8% 停在离 38.2%、50% 或 61.8% 不到 2.5 个百分点的地方 | 把这些位置随机挪动：19.7%，运气范围内 |
| 同一页 | 指数、外汇、加密货币，日线 | 13,446 个波段 | 从 23.6% 到 78.6% 的各个位置，第一次碰到时反弹的占 51.5% | 同样波段上的随机位置：51.3%，运气范围内 |
| [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives) | SPY，日线，1993 年起，回撤 61.8% 到 78.6% | 206 次 | 之后五天，比平时少涨 0.03% | 和平时的五天比，运气范围内。18 个版本里，没有一个赚得比随机入场多 |
| [Backtestle](https://www.backtestle.com/en/veri/strateji/ict-ote) | EUR/USD，15 分钟，2016–2026，扫荡加结构突破之后，在回撤 70.5% 处入场 | 308 笔 | 扣掉成本后 −0.17R | 同样的时刻、方向随机：−0.22R。重复 50 次，它比其中 66% 好 |
| [FibAlgo（我们）](README.zh-CN.md#ote最佳入场点回撤-62-到-79) | 七个美元货币对，周线，1974–2026，回撤 62% | 2,014 次 | 32.6% 在跌破起涨点之前，先创了新高 | 随机行情 29.9%–33.9%，运气范围内 |

## Killzone 和亚盘区间

说法是这样的：伦敦盘突破亚盘区间，扫掉那里的止损，然后价格掉头。

| 谁统计的 | 品种和周期 | 多少次 | 伦敦盘和亚盘区间 | 对照组 |
|---|---|---:|---|---|
| [FxBacktest](https://fxbacktest.app/asian-range-breakout/) | 7 个外汇货币对和黄金，15 分钟，2010–2026 | 反着突破做，24,811 笔 | 目标 1R，扣掉点差后 −0.19R，扣之前 +0.01R | 比随机入场好 0.03R，超出运气范围 |
| 同一页 | 同上 | 顺着突破做，29,737 笔 | 持有到伦敦时间 16:00，扣掉点差后 +0.03R。2018 年以后 +0.01R | 比随机入场好 0.04R，超出运气范围 |
| [RIP Backtest](https://ripbacktest.com/posts/asian-range-breakout-strategy-gold/) | 黄金，1 分钟，顺着突破做 | 3,846 天 | 扣掉成本后，目标 1R 是 +0.01R，持有到伦敦时间 16:00 是 +0.04R。前六年没有赚钱 | 把同样的交易随机换到别的日子，重复 500 次，它比这 500 次都好，超出运气范围 |
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/778873) | 黄金，1 小时，2008–2026 | 向上突破 2,026 天，向下突破 1,761 天 | 之后纽约盘朝反方向走的，占 48.9% 和 50.0% | 没有规律的话，也是一半左右：所有日子里，后半天上涨的占 50.3% |
| FibAlgo（我们），用[我们的开源指标](https://github.com/FibAlgo/free-tradingview-indicators/blob/main/indicators/ict-session-killzones-sweep-outcome-record.pine) | 黄金，1 小时，截至 2026 年 12 月 24 日的四年左右 | 只扫一边，805 次 | 伦敦 Killzone 结束时，收回区间里的占 38% | 换到一天里另外三个时段，同样统计：39%、48% 和 38% |
| 同上 | EUR/USD | 745 次 | 36% | 28%、42% 和 37% |
| 同上 | GBP/USD | 712 次 | 28% | 32%、46% 和 35% |

[本仓库的脚本](README.zh-CN.md#伦敦扫了亚盘价格会回来吗)可以在你自己的 K 线上统计这一项，同时给出随机行情的结果作对照。

## 银弹

在一天里固定的三个小时，等 FVG 出现后入场。最有名的是纽约时间 10:00–11:00。

| 谁统计的 | 品种和周期 | 多少笔 | 银弹（Silver Bullet） | 对照组 |
|---|---|---:|---|---|
| [FxBacktest](https://fxbacktest.app/ict-silver-bullet/) | 纳斯达克 100、标普 500、黄金、EUR/USD、GBP/USD，5 分钟，2015–2026 | 27,392 | 目标 2R，扣点差前 0.00R，扣掉后 −0.11R | 目标和止损一样远时，赢 49%，和随机入场一样 |
| 同一页，最好的一项 | 纳斯达克 100 和标普 500，10:00 的交易持有到收盘 | 3,445 | 扣掉点差后 +0.11R。如果要求先有扫荡，就是 −0.04R | 比随机入场好 0.16R。作者说，这个利润是 90 个结果里的一个，比了这么多次，还不足以排除运气 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/ict-silver-bullet-backtest/) | ES 和 NQ，1 分钟，2010–2024 | 12 项测试，每项 1,703 到 3,611 | 扣掉成本后，12 项全亏 | 目标 1R 时，6 项里有 5 项比随机入场少亏 0.02R 到 0.06R。目标 2R 时，没有一项更好 |
| [RIP Backtest](https://ripbacktest.com/posts/ict-silver-bullet-strategy-es/) | ES，5 分钟，2020–2026 | 四个版本，每个 569 到 673 | 扣掉成本后，每笔从 −16 美元到 +14 美元 | 把同样的交易随机换到别的日子：最好的版本比 94% 的结果好，及格线是 95% |

## 犹大摆动和 PO3

犹大摆动（Judas swing）是说，当天的第一波是假动作。PO3（Power of Three，也叫 AMD）是说，亚盘积累，伦敦盘假突破，纽约盘走出真正的方向。

| 谁统计的 | 品种和周期 | 多少次 | 规则 | 对照组 |
|---|---|---:|---|---|
| [Dobril Karakanchev](https://www.mql5.com/en/blogs/post/778873) | 黄金，1 小时，2008–2026 | 4,841 天 | 后来走势和纽约时间零点后第一波相反的，占 50.0% | 没有规律的话，也是一半左右：所有日子里，后半天上涨的占 50.3% |
| [RIP Backtest](https://ripbacktest.com/posts/ict-smart-money-concepts-backtests/) | NQ，1 分钟和 5 分钟，2020–2026 | 四个版本，每个 485 到 656 笔 | 扣掉成本后，每笔从 −118.93 美元到 +13.06 美元 | 把同样的交易随机换到别的日子：最好的版本比 52% 的结果好，两个纽约盘版本只比 2% 和 6% 的结果好 |
| [Veer Taylor](https://arxiv.org/abs/2610.35887)，论文预印本 | NQ，15 分钟，2022–2026 | 484 天有信号 | 信号和日线趋势一致时，对了 62% 到 71%；和趋势相反时，只对 25% 到 30% | 日线趋势本身：作者没有发现信号提供了趋势以外的信息 |

## 完整的 ICT 模型

先扫流动性，再出现结构转变，然后在 FVG 里入场，常叫“2022 模型”。

| 谁统计的 | 品种和周期 | 多少笔 | 模型 | 对照组 |
|---|---|---:|---|---|
| [stellar-research](https://github.com/stellar-research/strategy-autopsy/blob/main/registry/ict-01-mentorship-model.md) | ES 和 NQ，1 分钟，2010 年起 | 6,424 和 10,538 | 扣掉成本后 −0.18R 和 −0.24R | 比方向相反的同样交易好 0.06R 和 0.02R，运气范围内 |
| [同一作者的另一项测试](https://github.com/stellar-research/strategy-autopsy/blob/main/registry/ict-02-pick-best-levels.md) | ES 和 NQ，1 分钟，2010 年起 | 8,597 和 14,610 次机会 | 每次机会有九种入场和出场的搭配，事后挑出最好的那种 | 在随机价位上也这样挑，两边只相差 0.004R 和 0.000R，运气范围内 |
| [Trading Edge Journal](https://tradingedgejournal.com/blog/is-ict-trading-profitable/) | ES，5 分钟，2024–2026 | 2,002 个信号，成交了 72% | 扣掉成本后 −0.19R | 随机入场 −0.37R，超出运气范围 |
| [Samvrat Gowda](https://github.com/samvratgowda/SMC-vs-Baselines) | 标普 500 微型期货，1 分钟，2021–2026 | 355 | 扣掉成本后 −0.08R | 随机入场也是 −0.08R，运气范围内 |
| [tradingat50](https://tradingat50.com/strategies/ict-order-blocks/) | SPY 和 QQQ 从 2023 年起，黄金从 2016 年起，1 分钟和 5 分钟 | 约 850、850 和 2,486 天 | 比对照组好的参数组合，SPY 上有 37%，QQQ 上 29%，黄金上 60% | 同样的规则，用在 20 组随机挪动的价位上。黄金如果去掉 2026 年，就没有领先了 |

## 海龟汤

| 谁统计的 | 品种和周期 | 多少次 | 海龟汤（Turtle Soup） | 对照组 |
|---|---|---:|---|---|
| [RIP Backtest](https://ripbacktest.com/posts/turtle-soup-trading-strategy-es-futures/) | ES，日线形态，2010–2026 | 四个版本一共 1,107 笔 | 买假跌破的赚钱，卖假突破的亏钱 | 把同样的挂单随机换到别的日子：四个版本比 52% 到 84% 的结果好，及格线是 95% |
| [FibAlgo（我们）](README.zh-CN.md#海龟汤turtle-soup) | 九个美元货币对，周线，1974–2026 | 339 次 | 一周后反转的占 50.1% | 随机行情 44.4%–55.6%，运气范围内 |

## 496 只股票，44 个信号

[Harsha Tangirala](https://github.com/harshatangirala/smc-ict-research) 在标普 500 成分股的日线上，测了 44 个看涨和看跌信号，2010–2026 年，一共 2,037,750 笔：订单块、FVG、扫荡、BOS、CHoCH、位移（displacement）等等。十天之后，没有一个比同一只股票的随机入场好。如果不和随机入场比，44 个里有 38 个看着不错，因为股票本来就在涨。

## 没有写明次数的

- [Nambou SMT Odds](https://www.tradingview.com/script/Rsj5z8b1-Nambou-SMT-Odds-Do-SMT-Divergences-Really-Reverse/)：在你自己的图上，把 SMT 背离和普通的波段高低点放在一起比。用大约三年的 1 小时数据，背离之后反转的占 56%，普通高低点占 54%。
- [ICT Killzones vs Every Other Window](https://www.tradingview.com/script/UQvBoOP0-ICT-Killzones-vs-Every-Other-Window-Where-Do-They-Rank/)：也是在你自己的图上，给每个 Killzone 在所有同样长度的时段里排名。
- [Shepherd Mahadzva](https://doi.org/10.2139/ssrn.7430998)，论文预印本，四个外汇货币对：让程序根据数据自己选，扫荡之后是顺着做还是反着做，66 次里有 65 次选了顺着做。我们只读了摘要。

## 这份清单是怎么来的

我们搜索了网页、GitHub、TradingView 和 MQL5，所有数字都在 2026 年 12 月 24 日取自链接的原文。别人的统计我们没有重做，没找到的肯定还有。

**你知道别的有对照组的统计，或者这里有数字写错了？** 欢迎[提 Issue](https://github.com/FibAlgo/smart-money-concepts-backtest/issues)，中文、英文都可以。

仅供学习和研究，不构成投资建议。
