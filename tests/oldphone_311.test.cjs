// 3.1.1: the app on an old phone. Android 10 may still carry a WebView of 2019 (Chrome 74), whose browser drops a whole rule, or stops a whole
// script, at a word it does not know. So the page keeps to words that Chrome 74 knows, or has a second way beside the newer one:
//  - no :is( or :where( in a selector (Chrome 88); build.py writes them out as lists; no inset-inline (87): left and right, turned over for Urdu
//  - no optional chaining, no ??, no replaceAll ... in the scripts (80, 85): one of them would keep the whole app from starting
//  - light-dark() has plain colours beside it (123), gap in a flex row has margins (84)
// The emulator test of the APK starts the app on Android 10 and fails on any script error.
// Run with: node --test tests/oldphone_311.test.cjs
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const css = html.slice(html.indexOf('<style>'), html.indexOf('</style>')), js = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n');
// the code alone: texts, templates' words and comments are not code
const code = js.replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/(^|[\s;{}(,])\/\/[^\n]*/g, '$1');

test('selectors and sides that a WebView of 2019 knows', () => {
  for (const w of [':is(', ':where(', 'inset-inline', '@layer', '@container']) assert.ok(!css.includes(w), 'style: ' + w);
  for (const w of [':is(', ':where(', ':has(']) assert.ok(!js.includes(w), 'script: ' + w);
});

test('no newer syntax or method in the scripts', () => {
  for (const [w, re] of [['?.', /[\w)\]]\?\.[A-Za-z_$([]/], ['??', /[\w)\]] ?\?\? ?[\w'"([{]/], ['??= ||= &&=', /(\?\?|\|\||&&)=/], ['replaceAll', /\.replaceAll\(/], ['structuredClone', /structuredClone\(/], ['hasOwn', /Object\.hasOwn\(/], ['toSorted, findLast', /\.(toSorted|toReversed|findLast|findLastIndex)\(/], ['allSettled, any', /Promise\.(allSettled|any)\(/], ['replaceChildren', /\.replaceChildren\(/], ['1_000', /[^\w.]\d+_\d{3}\b(?!['"`\w])/]]) {
    const m = code.match(re); assert.ok(!m, `${w}: ${m && code.slice(Math.max(0, m.index - 60), m.index + 40)}`);
  }
  assert.ok(!/\)\.at\(-?\d|\]\.at\(-?\d/.test(code), 'Array.at');
});

test('colours and gaps have their second way', () => {
  assert.ok(css.includes('@supports not (color: light-dark(#000, #fff))'), 'plain colours'); assert.ok(css.includes('.nogap .btns>*{margin-inline-end:'), 'margins for a missing gap'); assert.ok(js.includes("classList.add('nogap')"), 'the class is set');
});
