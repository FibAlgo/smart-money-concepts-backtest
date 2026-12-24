'use strict';
// Reads the file, hands it to Python in the background and shows what comes back. Nothing here counts anything: that is smc_backtest.py.
const HOME = 'fibalgo.github.io/smart-money-concepts-backtest';
const PYODIDE = '314.0.8';
const PLACES = [
  { url: 'https://cdn.jsdelivr.net/npm/pyodide@' + PYODIDE + '/' },
  // has all of it but Python's standard library, so that one comes from here
  { url: 'https://registry.npmmirror.com/pyodide/' + PYODIDE + '/files/', library: new URL('web/python_stdlib.zip', document.baseURI).href },
];
const zone = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
if (/Shanghai|Urumqi|Chongqing|Harbin/.test(zone)) PLACES.reverse(); // the second one is quicker in mainland China
const FIRST = 200;
const ALL = 1000;
const touch = matchMedia('(pointer: coarse)').matches;
const HANDS = Math.max(1, Math.min(touch ? 2 : 6, (navigator.hardwareConcurrency || 2) - 1));

const wanted = new URLSearchParams(location.search).get('lang') || navigator.language || 'en';
const zh = /^zh/i.test(wanted);
const T = zh ? TEXT.zh : TEXT.en;
const $ = (id) => document.getElementById(id);
const fill = (text, values) => text.replace(/[{]([a-z]+)[}]/g, (_, name) => values[name]);
const number = (n) => n.toLocaleString('en-US');
const bare = (name) => name.replace(/[.][^.]*$/, '');
function el(tag, kind, text) {
  const x = document.createElement(tag);
  if (kind) x.className = kind;
  if (text !== undefined) x.textContent = text;
  return x;
}

// --- language
if (zh) {
  document.documentElement.lang = 'zh-CN';
  document.title = T.title + ' ICT / SMC 在线回测';
  for (const x of document.querySelectorAll('[data-t]')) if (T[x.dataset.t]) x.textContent = T[x.dataset.t];
  for (const id of ['sources', 'how']) $(id).replaceChildren(...T[id].map((text) => el('li', '', text)));
  Object.assign($('other'), { href: '?lang=en', lang: 'en', textContent: 'English' });
  $('rules').href = 'https://github.com/FibAlgo/smart-money-concepts-backtest/blob/main/README.zh-CN.md#每个概念是怎么统计的';
  $('ta').href += '?lang=zh';
  for (const x of document.querySelectorAll('.library')) x.href = x.href.replace('.com/library', '.com/zh/library') + '-zh';
}
if (touch) document.querySelector('[data-t=drop]').textContent = T.dropTouch;

// --- the table
const outside = (r) => r.verdict === 'ABOVE' || r.verdict === 'BELOW';

function table(rows, own, sides) {
  const values = rows.flatMap((r) => [r.real, r.low, r.high]);
  const low = 10 * Math.floor(Math.min(...values) / 10);
  const high = 10 * Math.ceil(Math.max(...values) / 10);
  const step = high - low > 50 ? 20 : 10;
  const at = (value) => (100 * (value - low)) / (high - low) + '%';
  const box = el('div', 'rows');
  box.setAttribute('role', 'table');
  const line = (kind, cells) => {
    const x = el('div', 'row ' + kind);
    x.setAttribute('role', 'row');
    for (const cell of cells) cell.setAttribute('role', kind === 'head' ? 'columnheader' : 'cell');
    x.append(...cells);
    box.append(x);
  };
  const axis = el('div', 'axis');
  for (let value = low; value <= high; value += step) {
    const mark = el('span', '', value + '%');
    mark.style.left = at(value);
    axis.append(mark);
  }
  line('head', [el('div', '', T.rule), axis, el('div', 'n', T.cases), el('div', 'n', own ? T.yours : T.real), el('div', 'n', T.luck), el('div')]);
  for (const r of rows) {
    const name = el('div', 'name', (own ? T.candles : { ...T.candles, ...T.weeks })[r.key] || r.label);
    if (own && T.why[r.key]) name.append(el('small', '', T.why[r.key]));
    if (sides) name.append(el('small', '', fill(T.sides, { up: r.text[3], down: r.text[4] })));
    if (r.others && r.others.length) name.append(el('small', '', fill(T.kzOthers, { low: r.others[0], high: r.others[1], more: r.others[2], n: r.others[3] })));
    const scale = el('div', 'scale');
    scale.setAttribute('aria-hidden', 'true');
    scale.style.setProperty('--step', (100 * step) / (high - low) + '%');
    const bar = el('b');
    bar.style.left = at(r.low);
    bar.style.width = (100 * (r.high - r.low)) / (high - low) + '%';
    const dot = el('i');
    dot.style.left = at(r.real);
    scale.append(bar, dot);
    const cells = [[T.cases, number(r.n)], [own ? T.yours : T.real, r.text[0]], [T.luck, r.text[1].replace('%', '') + T.to + r.text[2]]].map(([title, text]) => {
      const x = el('div', 'n', text);
      x.dataset.name = title;
      return x;
    });
    line(outside(r) ? 'out' : '', [name, scale, ...cells, el('div', 'verdict', T.verdict[r.verdict])]);
  }
  return box;
}

/** With ten rows, one outside its bar is no news. Only what 5% of the made-up markets or fewer show too is worth a headline. */
const standsOut = (k, asMany) => k > 0 && asMany <= 5;

/** What the dots and bars are. It stands above the table: read later, 35% looks like a bad win rate. */
function legend(rows, own) {
  const key = el('div', 'key');
  key.append(el('span', '', own ? T.keyYours : T.keyReal), el('span', 'luck', T.keyLuck));
  if (rows.some(outside)) key.append(el('span', 'orange', T.keyOrange));
  const box = el('div');
  box.append(key, el('p', 'dim', own ? T.howYours : T.howReal));
  return box;
}

// --- Python in the background
const load = async (path) => {
  const answer = await fetch(path, { cache: 'no-cache' });
  if (!answer.ok) throw new Error(path + ': ' + answer.status);
  return answer;
};
let parts;
let crew = []; // crew[0] also counts the real chart and makes the table

async function hire() {
  parts = parts || Promise.all(['smc_backtest.py', 'web/page.py', 'web/worker.js'].map(async (path) => (await load(path)).text()));
  const [script, glue, source] = await parts;
  const worker = new Worker(URL.createObjectURL(new Blob([source], { type: 'text/javascript' })), { type: 'module' });
  const waiting = new Map();
  let last = 0;
  worker.onmessage = ({ data }) => {
    const { yes, no } = waiting.get(data.id);
    waiting.delete(data.id);
    if (data.error) no(new Error(data.error));
    else yes(data.out);
  };
  worker.onerror = (e) => {
    for (const { no } of waiting.values()) no(new Error(e.message || 'worker stopped'));
    waiting.clear();
  };
  const ask = (type, arg, more) => new Promise((yes, no) => {
    last += 1;
    waiting.set(last, { yes, no });
    worker.postMessage({ id: last, type, arg, ...more });
  });
  await ask('start', null, { script, glue, places: PLACES });
  return ask;
}

// --- one chart
let job = null;
const say = (text, bad) => {
  $('state').textContent = text;
  $('state').className = bad ? 'error' : 'dim';
};
const fraction = (x) => {
  $('bar').hidden = x === null;
  $('bar').firstElementChild.style.width = 100 * (x || 0) + '%';
};

function fail(text) {
  $('headline').textContent = '';
  fraction(null);
  say(text, true);
}

/** What the script says about the files, in the language of the page */
function facts(one, notes) {
  const lines = [];
  for (const note of notes) {
    const file = note.match(/^(.*): ([0-9,]+) candles of ([0-9.]+) ([a-z]+?)s?, ([0-9-]+) to ([0-9-]+)(?:, ([0-9]+) unreadable rows left out)?$/);
    if (file) one.charts.push(file.slice(2, 7)); // the picture names the chart too
    const moved = note.match(/^ *It (rose|fell) ([0-9]+)%/);
    const pair = note.match(/^SMT divergence: ([0-9,]+) shared candles, their moves correlate ([0-9.-]+)(?:, so (.*) is read upside down)?$/);
    const apart = note.match(/^SMT divergence left out: the two files share ([0-9]+)/);
    const starts = (note.match(/the weeks in this file start at (.*?)[.] Forex/i) || [])[1];
    if (/^SMT divergence needs a second|^ *The times in this file name/.test(note)) continue; // there is a button for the first one
    if (/^ *Killzones left out: they need/.test(note)) one.long = true;
    else if (/^ *Killzones left out/.test(note)) Object.assign(one, { unnamed: true, starts });
    else if (/^ *Check the clock/.test(note)) one.checked = starts;
    else if (moved) {
      one.trend = true;
      lines.push(fill(T.trend[moved[1]], { p: moved[2] }));
    } else if (zh && file) {
      const candle = (file[3] === '1' && !/hour|minute/.test(file[4]) ? '' : file[3] + ' ') + T.units[file[4]];
      lines.push(fill(T.file, { name: file[1], candle, n: file[2], from: file[5], until: file[6] }) + (file[7] ? fill(T.bad, { n: file[7] }) : ''));
    } else if (zh && pair) {
      lines.push(fill(T.pair, { n: pair[1], r: pair[2] }) + (pair[3] ? fill(T.turned, { name: pair[3] }) : ''));
    } else if (zh && apart) lines.push(fill(T.apart, { n: apart[1] }));
    else lines.push(note);
  }
  $('facts').replaceChildren(...lines.map((text) => el('p', 'dim', text)));
}

function reason(text) {
  if (!zh) return text;
  const holes = text.match(/^(.*): ([0-9]+) of ([0-9]+) rows could not be read, .*? The first of these rows: (.*)$/s);
  if (holes) return fill(T.holes, { name: holes[1], n: holes[2], all: holes[3], row: holes[4] });
  const short = text.match(/^(.*): ([0-9]+) candles could be read and ([0-9]+) rows could not/);
  return short ? fill(T.short, { name: short[1], n: short[2], bad: short[3] }) : / is empty[.]$/.test(text) ? T.empty : text;
}

/** Counts made-up markets until there are `goal` of them, with every worker that is there. */
function countUp(one, goal) {
  return new Promise((yes, no) => {
    const before = one.done.length;
    const began = performance.now();
    let open = 0;
    const enough = () => one.done.length >= goal || (one.stop && !open);
    const progress = () => {
      const done = one.done.length;
      one.pace = (performance.now() - began) / (done - before) / 1000;
      const left = one.pace * (goal - done);
      const time = done - before < 6 ? '' : left < 90 ? fill(T.seconds, { n: Math.max(1, Math.round(left)) }) : fill(T.minutes, { n: Math.round(left / 60) });
      say(fill(T.progress, { done: number(done), goal: number(goal) }) + time);
      fraction(done / goal);
    };
    const hand = async (i) => {
      crew[i] = crew[i] || hire();
      const ask = await crew[i];
      if (one.gone()) return;
      if (!one.ready.has(i)) {
        one.ready.add(i);
        await ask('load', [one.names, one.clock], { files: one.files });
      }
      if (i === 0 && !one.look) one.look = (await ask('count')).look;
      while (!one.gone() && !one.stop && one.done.length + open < goal) {
        const some = one.queue.splice(0, 2);
        open += some.length;
        try {
          one.done.push(...(await ask('coins', some)));
        } catch (e) {
          one.queue.unshift(...some);
          throw e;
        } finally {
          open -= some.length;
        }
        if (!one.gone()) progress();
        if (enough()) yes();
      }
      if (enough()) yes();
    };
    hand(0).catch(no);
    for (let i = 1; i < HANDS; i++) {
      hand(i).catch(() => { // no memory for one more Python: the first one does its share
        crew[i] = null;
        one.ready.delete(i);
        return hand(0);
      }).catch(no);
    }
  });
}

/** MetaTrader files don't say on which clock their times are. Only the reader knows. */
function clockPicker(one) {
  const box = el('div', 'clock');
  const label = el('label', '', T.tzAsk);
  const select = el('select');
  select.id = 'tz';
  label.htmlFor = 'tz';
  for (const [value, name] of Object.entries(T.tz)) select.append(new Option(name, value));
  for (let h = -11; h <= 13; h++) {
    const value = 'UTC' + (h > 0 ? '+' : '') + (h || '');
    select.append(new Option(value + T.tzYear, value));
  }
  select.value = one.clock || '';
  select.onchange = () => start(one.files, one.example, select.value);
  const starts = one.starts || one.checked;
  box.append(label, select);
  if (!one.clock) box.append(el('small', '', T.tzNote + (starts ? fill(T.tzStarts, { starts: T.once(starts) }) : '') + T.tzHint));
  return box;
}

function killzones(one, rows) {
  const box = el('div');
  box.id = 'killzones';
  if (one.long && !rows.length) box.append(el('p', 'dim', T.kzShort));
  if (!rows.length && !one.unnamed && !one.clock) return box;
  box.append(el('h3', '', T.kzTitle));
  if (one.unnamed || one.clock) {
    one.picker = one.picker || clockPicker(one);
    box.append(one.picker);
  }
  if (rows.length) box.append(el('p', 'dim', T.kzHours), table(rows, true));
  if (rows.length && one.checked && !one.example) box.append(el('p', 'dim', fill(T.kzCheck, { starts: T.once(one.checked) })));
  return box;
}

async function show(one) {
  const ask = await crew[0];
  const r = await ask('result', one.done);
  if (one.gone()) return;
  if (r.error) return fail(reason(r.error));
  const n = one.done.length;
  const all = r.rows.concat(r.killzones);
  const count = (verdict) => all.filter((x) => x.verdict === verdict).length;
  const [more, less, few] = [count('ABOVE'), count('BELOW'), count('too few cases')];
  const judged = all.length - few;
  const final = n >= ALL; // before that a dot near the edge of its bar can still change sides, and people share the headline
  const rare = standsOut(more + less, r.as_many);
  $('headline').textContent = !judged ? T.nothing : !final ? T.early : rare ? T.headline(judged, more, less) : T.none;
  const notes = [final || !judged ? '' : fill(T.earlyNote, { n: number(n) }), one.example ? T.made : !final || !judged ? '' : more + less ? T.outside(Math.round(r.as_many), judged, more + less, less, rare) : T.insideNote,
                 few && judged ? T.few : ''];
  const box = el('div');
  box.append(...notes.filter(Boolean).map((text) => el('p', '', text)), legend(all, true), el('p', 'dim', T.mirror), table(r.rows, true, one.trend));
  box.append(killzones(one, r.killzones));
  const [compared, changed] = one.look;
  box.append(el('p', changed ? 'error' : 'dim', changed ? fill(T.lookBad, { n: number(compared), k: number(changed) }) : T.lookOk));
  if (final) box.append(el('p', 'dim', T.full));
  $('result').replaceChildren(box);
  $('printed').textContent = '$ python smc_backtest.py ' + one.names.join(' ') + ' --details' + (one.clock ? ' --tz ' + one.clock : '') + (n === ALL ? '' : ' --coins ' + n) + '\n' + r.printed;
  $('tools').hidden = $('all').hidden = $('next').hidden = false;
  $('save').hidden = $('copy').hidden = !final;
  $('second').hidden = one.files.length > 1 || Boolean(one.example);
  one.result = r;
  $('out').dataset.markets = n;
}

async function go(one, goal) {
  try {
    one.stop = false;
    await countUp(one, goal);
    if (one.gone()) return;
    const first = !one.result;
    if (first) say(T.working);
    await show(one);
    if (one.gone() || !one.result) return;
    if (first && one.clock) $('killzones').scrollIntoView({ block: 'start' });
    if (goal === FIRST && !touch && one.pace * (ALL - one.done.length) < 180) {
      $('more').textContent = T.stop;
      $('more').hidden = false;
      return go(one, ALL);
    }
    say('');
    fraction(null);
    $('more').textContent = T.more;
    $('more').hidden = one.done.length >= ALL;
  } catch (e) {
    console.error(e);
    if (!one.gone()) fail(T.broken);
  }
}

function clear() {
  $('out').hidden = false;
  delete $('out').dataset.markets;
  $('facts').replaceChildren();
  $('result').replaceChildren();
  $('tools').hidden = $('all').hidden = $('more').hidden = $('next').hidden = true;
}

async function start(files, example, clock) {
  const one = { files, example, clock: clock || '', names: files.map((f) => f.name), charts: [], done: [], queue: [...Array(ALL).keys()], ready: new Set([0]) };
  one.gone = () => job !== one;
  job = one;
  clear();
  $('headline').textContent = one.names.join(' + ');
  say(T.python);
  fraction(0);
  $('out').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  let ask;
  try {
    crew[0] = crew[0] || hire();
    ask = await crew[0];
  } catch (e) {
    console.error(e);
    crew = [];
    parts = undefined;
    if (!one.gone()) fail(T.offline);
    return;
  }
  if (one.gone()) return;
  say(T.reading);
  try {
    const read = await ask('load', [one.names, one.clock], { files });
    if (one.gone()) return;
    if (read.error) return fail(reason(read.error));
    facts(one, read.notes);
    say(T.counting);
  } catch (e) {
    console.error(e);
    return fail(T.broken);
  }
  return go(one, FIRST);
}

// --- files and buttons
async function take(list, first) {
  const files = [];
  for (const file of list) files.push({ name: file.name.replace(/[/]/g, '_'), bytes: new Uint8Array(await file.arrayBuffer()) });
  const all = [...(first || []), ...files];
  if (!files.length) return;
  if (all.length === 2 && all[0].name === all[1].name) all[1] = { ...all[1], name: '2-' + all[1].name };
  const stop = all.length > 2 ? T.two : all.some((f) => /[.]xlsx?$/i.test(f.name)) ? T.excel : '';
  if (stop) {
    job = null;
    clear();
    return fail(stop);
  }
  return start(all, false, first && job ? job.clock : '');
}

$('choose').onclick = () => $('file').click();
$('second').onclick = () => $('file2').click();
$('file').onchange = (e) => take([...e.target.files]).finally(() => { e.target.value = ''; });
$('file2').onchange = (e) => take([...e.target.files].slice(0, 1), job && job.files).finally(() => { e.target.value = ''; });
addEventListener('dragover', (e) => {
  e.preventDefault();
  $('drop').classList.add('over');
});
for (const type of ['dragleave', 'drop']) addEventListener(type, () => $('drop').classList.remove('over'));
addEventListener('drop', (e) => {
  e.preventDefault();
  take([...e.dataTransfer.files]);
});
$('example').onclick = async () => {
  try {
    const answer = await load('examples/random_tradingview.csv');
    await start([{ name: 'made_up_chart.csv', bytes: new Uint8Array(await answer.arrayBuffer()) }], true);
  } catch (e) {
    console.error(e);
    clear();
    fail(T.offline);
  }
};
$('more').onclick = () => {
  if (!job || !job.result) return;
  if (job.done.length < ALL && $('more').textContent === T.stop) {
    job.stop = true;
    return;
  }
  $('more').textContent = T.stop;
  go(job, ALL);
};

/** What the saved picture says. It is often seen without the page around it. web/picture.js draws it. */
function picture(one) {
  const words = T.share;
  const rows = one.result.rows.concat(one.result.killzones).map((r) => ({ ...r, name: words.rules[r.key] || r.label }));
  const count = (verdict) => rows.filter((r) => r.verdict === verdict).length;
  const [more, less, judged] = [count('ABOVE'), count('BELOW'), rows.length - count('too few cases')];
  const [, size, unit] = one.charts[0];
  const n = number(one.charts.reduce((sum, x) => sum + Number(x[0].replace(/,/g, '')), 0)); // several files are counted together
  const days = one.charts.flatMap((x) => x.slice(-2)).sort();
  const [from, until] = [days[0], days[days.length - 1]];
  const rare = standsOut(more + less, one.result.as_many);
  return {
    tag: one.example ? words.made : '',
    about: one.example ? [words.random] : [words.chart(one.names.map(symbolOf).join(' + '), size, unit), words.candles(n), words.months(from, until)],
    hit: judged ? String(rare ? more : 0) : '?', of: judged ? words.of(judged) : '', found: rare && more > 0, lines: !judged ? words.nothing : rare ? words.lines(judged) : words.none(judged), after: judged > 0 && words.after,
    scale: words.scale, heads: words.heads, few: words.few, groups: [{ rows }],
    notes: [words.wins, one.example ? words.madeNote : more + less ? words.outside(Math.round(one.result.as_many), more + less) : words.inside],
    invite: words.invite, address: HOME,
  };
}
$('save').onclick = () => {
  const name = $('save').textContent;
  $('save').textContent = T.saving;
  drawPicture(picture(job)).toBlob((blob) => {
    const link = el('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'smc-vs-luck-' + bare(job.names[0]) + '.png';
    link.click();
    $('save').textContent = name;
  }, 'image/png');
};
$('copy').onclick = async () => {
  const lines = [fill(T.copyHead, { name: job.names.map(bare).join(' + ') })];
  for (const r of job.result.rows.concat(job.result.killzones)) lines.push((T.candles[r.key] || r.label) + ' • ' + r.text[0] + ' (' + fill(T.copyLuck, { low: r.text[1], high: r.text[2] }) + ', n=' + number(r.n) + ')');
  lines.push(T.copyEnd + 'https://' + HOME + '/');
  await navigator.clipboard.writeText(lines.join('\n'));
  const name = $('copy').textContent;
  $('copy').textContent = T.copied;
  setTimeout(() => { $('copy').textContent = name; }, 1800);
};

// --- the Fed's rates, from the file that the script has written
const LABELS = {
  'Order block holds': 'order block|all', 'Liquidity sweep reverses': 'sweep|4', 'Breaker block turns price away': 'breaker|breaker',
  'Mitigation block turns price away': 'breaker|mitigation', 'OTE pullback resumes the move': 'ote|62%', 'SMT divergence reverses': 'smt|10',
  'Weak high or low breaks first': 'strong weak|first', 'Turtle Soup reverses': 'turtle|1', 'Quarterly Theory: Q3 reverses Q2': 'quarterly|week',
  'Fair value gap fills': 'fvg|filled', 'Fair value gap holds': 'fvg|holds',
};
(async () => {
  const text = await (await load('results/fed.txt')).text();
  const rows = [];
  for (const line of text.split('\n')) {
    const m = line.match(/^([^ ].*?) {2,}([0-9,]+) +([0-9.]+)% +([0-9.]+)% to +([0-9.]+)% +([^ ].*)$/);
    if (m && LABELS[m[1]]) rows.push({ key: LABELS[m[1]], label: m[1], n: Number(m[2].replace(/,/g, '')), real: +m[3], low: +m[4], high: +m[5], verdict: m[6].trim(), text: [m[3] + '%', m[4] + '%', m[5] + '%'] });
  }
  const [, from, to] = text.match(/([0-9]{4}-[0-9]{2}-[0-9]{2}) to ([0-9]{4}-[0-9]{2}-[0-9]{2})/);
  if (rows.length < 9) return;
  const inside = rows.filter((r) => !outside(r)).length;
  $('fedText').textContent = fill(T.fed, { from, to, what: inside === rows.length ? T.fedNone : fill(T.fedSome, { inside, n: rows.length }) });
  $('fedTable').replaceChildren(legend(rows, false), table(rows, false));
})().catch((e) => console.error(e)); // the picture stays
