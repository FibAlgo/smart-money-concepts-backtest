"""Does the page in the browser say the same as the command line, and does your file stay where it is?

    pip install playwright && playwright install chromium
    python tests/test_page.py [folder for pictures]
"""
import os
import random
import struct
import subprocess
import sys
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, 'examples')
SHOTS = sys.argv[1] if len(sys.argv) > 1 else None
ALLOWED = {'127.0.0.1', 'cdn.jsdelivr.net', 'registry.npmmirror.com'}


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def command_line(arguments):
    run = [sys.executable, os.path.join(ROOT, 'smc_backtest.py')] + arguments
    return subprocess.run(run, cwd=EXAMPLES, stdout=subprocess.PIPE, check=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1')).stdout.strip()


def open_page(browser, address, width, **more):
    page = browser.new_page(viewport={'width': width, 'height': 900}, accept_downloads=True, **more)
    problems, asked = [], []
    page.on('pageerror', lambda e: problems.append(str(e)))
    page.on('console', lambda m: problems.append(m.text) if m.type == 'error' else None)
    page.on('request', lambda r: asked.append(r))
    page.goto(address)
    return page, problems, asked


def shot(page, name):
    if SHOTS:
        page.screenshot(path=os.path.join(SHOTS, name + '.png'), full_page=True)


def no_overflow(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'the page is wider than the screen'


def compare(page, markets=''):
    """The page names its own command: run it and compare every line."""
    page.wait_for_selector('#out[data-markets%s]' % (markets and '="%s"' % markets), timeout=600000)
    early, saving = page.evaluate('[document.getElementById("headline").textContent, !document.getElementById("save").hidden]')
    assert markets != '1000' or 'stands out from luck' in early or 'above luck' in early or '随机范围' in early or '超出运气' in early, early
    assert (markets == '1000') == saving == (early not in ('First look: the result can still change', '初步结果，还可能变化')), early
    command, shown = page.text_content('#printed').split('\n', 1)
    assert command.startswith('$ python smc_backtest.py ')
    assert shown.strip() == command_line(command.split()[3:]), 'the page and the command line differ: ' + command
    no_overflow(page)
    return command


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=ROOT))
Thread(target=server.serve_forever, daemon=True).start()
home = 'http://127.0.0.1:%d/' % server.server_port
if SHOTS:
    os.makedirs(SHOTS, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    for names, language, width in ((['random_tradingview.csv'], 'en', 1280), (['random_mt5.csv'], 'zh', 390), (['random_tradingview.csv', 'random_mt5.csv'], 'en', 390)):
        page, problems, asked = open_page(browser, home + '?lang=' + language, width)
        page.wait_for_selector('#fedTable .row >> nth=9')
        no_overflow(page)
        page.set_input_files('#file', [os.path.join(EXAMPLES, name) for name in names])
        print('As on the command line:', language, width, compare(page))
        shot(page, '-'.join([language, str(width)] + names))
        if 'random_mt5.csv' in names:  # the file doesn't name its time zone
            before = page.locator('#killzones .row').count()
            page.select_option('#tz', 'NY+7')
            print('As on the command line:', language, width, compare(page))
            assert page.locator('#killzones .row').count() == 3 and before == (3 if len(names) == 2 else 0)
            shot(page, '-'.join([language, str(width)] + names + ['clock']))
        else:
            assert page.locator('#killzones .row').count() == 3 and not page.locator('#tz').count()
        if len(names) == 1:  # the whole count, and the picture
            print('As on the command line:', language, width, compare(page, '1000'))
            shot(page, '-'.join([language, str(width)] + names + ['1000']))
            with page.expect_download() as picture:
                page.locator('#save').click()
            with open(picture.value.path(), 'rb') as file:
                size = struct.unpack('>II', file.read(24)[16:])
            assert size[0] == 1600 and size[1] > 1000, 'the picture is %d x %d' % size
            assert page.evaluate('[TEXT.en, TEXT.zh].every((x) => Object.keys(x.candles).every((key) => x.share.rules[key]))'), 'a rule has no short name for the picture'
            if SHOTS:
                picture.value.save_as(os.path.join(SHOTS, 'picture-%s.png' % language))
        assert not problems, problems
        assert {urlsplit(r.url).hostname for r in asked if not r.url.startswith(('blob:', 'data:'))} <= ALLOWED, 'the page asks a place it should not know'
        assert all(r.method == 'GET' and not r.post_data for r in asked), 'the page sends something'
        page.close()

    page, problems, asked = open_page(browser, home, 390)  # a chart that rises, in the format of Dukascopy
    with tempfile.TemporaryDirectory() as folder:
        rising, price, rng = os.path.join(folder, 'rising.csv'), 100, random.Random(4)
        with open(rising, 'w') as file:
            file.write('Gmt time,Open,High,Low,Close,Volume\n')
            for i in range(900):
                start, price = price, price + rng.gauss(.15, 1)
                file.write('%02d.%02d.2026 %02d:00:00.000,%.2f,%.2f,%.2f,%.2f,1\n' % (
                    1 + i // 24 % 28, 1 + i // 24 // 28, i % 24, start, max(start, price) + rng.random(), min(start, price) - rng.random(), price))
        page.set_input_files('#file', rising)
        page.wait_for_selector('#out[data-markets]', timeout=300000)
    assert 'Price rose' in page.inner_text('#facts') and 'Bullish' in page.inner_text('#result'), page.inner_text('#out')
    no_overflow(page)
    shot(page, 'rising')
    assert not problems, problems
    page.close()
    print('A rising chart says so, and shows bullish and bearish cases')

    page, problems, asked = open_page(browser, home, 1280)  # a file that is too short, then a good one
    with tempfile.TemporaryDirectory() as folder:
        short = os.path.join(folder, 'short.csv')
        with open(short, 'w') as file:
            file.write('time,open,high,low,close\n2026-01-05 10:00,1,2,1,2\n')
        page.set_input_files('#file', short)
        page.wait_for_selector('#state.error', timeout=120000)
    assert 'short.csv: 1 candles could be read' in page.inner_text('#state'), page.inner_text('#state')
    page.set_input_files('#file', os.path.join(EXAMPLES, 'random_mt5.csv'))
    page.wait_for_selector('#out[data-markets]', timeout=300000)
    assert not problems, problems
    page.close()

    page, problems, asked = open_page(browser, home + '?lang=zh', 1280, timezone_id='Asia/Shanghai')  # Python comes from the mirror, its library from us
    page.click('#example')
    page.wait_for_selector('#out[data-markets]', timeout=300000)
    assert not problems, problems
    assert {urlsplit(r.url).hostname for r in asked if not r.url.startswith(('blob:', 'data:'))} == {'127.0.0.1', 'registry.npmmirror.com'}, 'the mirror was not enough'
    browser.close()
    print('In mainland China the page works without jsDelivr')
print('A file that is too short is refused, and the next one is counted')
print('Nothing was sent, and only this server and %s were asked' % ', '.join(sorted(ALLOWED - {'127.0.0.1'})))
