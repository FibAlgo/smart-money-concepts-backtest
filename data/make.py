"""Downloads the central banks' rates again and writes fed_h10.csv and ecb.csv next to this file.

    python data/make.py               up to 2026-12-18, the last day of the published numbers
    python data/make.py 2027-06-30    up to another day; the numbers in the README change with it
"""
import csv
import io
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

FED = 'https://www.federalreserve.gov/releases/h10/data/FRB_h10_xml.zip'
ECB = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip'
PAIRS = {'AL': 'AUDUSD', 'EU': 'EURUSD', 'UK': 'GBPUSD', 'NZ': 'NZDUSD', 'CA': 'USDCAD', 'SZ': 'USDCHF', 'JA': 'USDJPY', 'NO': 'USDNOK', 'SD': 'USDSEK'}
EURO = ('USD', 'GBP', 'AUD', 'NZD', 'CAD', 'CHF', 'JPY', 'SEK', 'NOK')
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    ask = urllib.request.Request(url, headers={'User-Agent': 'smart-money-concepts-backtest (+https://github.com/FibAlgo)'})
    return zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(ask, timeout=120).read()))


def write(name, head, rows):
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as file:
        out = csv.writer(file, lineterminator='\n')
        out.writerow(head)
        out.writerows(rows)
    print(name, len(rows), 'days,', rows[0][0], 'to', rows[-1][0])


def main(last='2026-12-18'):
    rates, pair = {}, None
    with get(FED) as z, z.open(next(n for n in z.namelist() if n.endswith('H10_data.xml'))) as file:
        for event, e in ET.iterparse(file, events=('start', 'end')):
            tag = e.tag.rsplit('}', 1)[-1]
            if tag == 'Series' and event == 'start':
                name = re.fullmatch(r'RXI(?:\$US)?_N\.B\.(\w\w)', e.get('SERIES_NAME', ''))
                pair = PAIRS.get(name.group(1)) if name else None
            elif tag == 'Obs' and event == 'end':
                day = e.get('TIME_PERIOD')
                if pair and e.get('OBS_STATUS') == 'A' and '1973-11-01' <= day <= last:
                    rates.setdefault(day, {})[pair] = e.get('OBS_VALUE')
                e.clear()
            elif tag == 'Series':
                e.clear()
    pairs = sorted(PAIRS.values())
    write('fed_h10.csv', ['date'] + pairs, [[day] + [rates[day].get(p, '') for p in pairs] for day in sorted(rates)])
    with get(ECB) as z:
        rows = list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), 'utf-8')))
    write('ecb.csv', ['date'] + list(EURO), sorted([r['Date']] + [r[c] for c in EURO] for r in rows if r['Date'] <= last))


if __name__ == '__main__':
    main(*sys.argv[1:2])
