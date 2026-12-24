# The rates

| File | What is in it | Source |
|---|---|---|
| `fed_h10.csv` | Noon rates in New York, one a day, from November 1973 to 18 December 2026: nine currencies and the US dollar | Board of Governors of the Federal Reserve System, [Foreign Exchange Rates, H.10](https://www.federalreserve.gov/releases/h10/) |
| `ecb.csv` | Euro reference rates, one a day, from January 1999 to 18 December 2026: units of each currency for one euro | European Central Bank, [Euro foreign exchange reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/) |

The numbers are as published, only put into one table. `python data/make.py` downloads both again. All counts and percentages in this repository are our own calculations; neither bank has checked or endorsed them.
