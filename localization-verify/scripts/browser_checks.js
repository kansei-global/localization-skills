#!/usr/bin/env node
/* Browser checks of a localized site: overflow, direction and visible source text.
 *
 * This is a template. It needs the "playwright" package and a Chromium browser
 * (npm install playwright, then npx playwright install chromium). Adapt the
 * INTERACTIONS list to open the menus, dialogs and form states of your own site.
 *
 * Usage:
 *   node browser_checks.js --base http://localhost:8000 --locale /ar/ \
 *        [--source /] [--paths /,/pricing/,/contact/] [--widths 390,1366] \
 *        [--lang ar] [--dir rtl] [--min-words 3] [--allow-same FILE] \
 *        [--shots DIR] [--allow-external] [--no-source-text-check]
 *
 *   --base     address of a local server that serves the built site
 *   --locale   path prefix of the locale to check, with slashes
 *   --source   path prefix of the source language, default /
 *   --paths    page paths below the prefix, default /
 *   --widths   viewport widths in CSS pixels, default 390,1366 (a phone and a desktop)
 *   --lang     expected <html lang>     --dir  expected direction, ltr or rtl
 *   --min-words  shortest text that counts as left-over source text, default 3
 *   --allow-same text file, one exact text per line, that may stay in the source language
 *   --shots    folder for full-page screenshots, one per page and width
 *   --allow-external  let the page load outside resources. By default every request
 *              that does not go to --base is blocked, so nothing leaves the machine
 *              and no form or tracker is triggered by the test
 *
 * Checks, per page and width:
 *   1. the page answers 200 and throws no script errors
 *   2. <html lang> and the computed direction of <body> are as expected
 *   3. no horizontal overflow: the document is not wider than the viewport
 *      (the elements that stick out are listed)
 *   4. no text is cut: elements that hide overflow and hold more text than fits
 *      are listed, unless the source page cuts the same element
 *   5. no source text is left on screen: a visible text of the locale page that is
 *      word for word a visible text of the source page fails the check
 * Exit code 0 only when every check passes.
 */
const fs = require('fs');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) {
  console.error('The playwright package is not installed. Run: npm install playwright && npx playwright install chromium');
  process.exit(2);
}

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i < 0 ? def : (process.argv[i + 1] && !process.argv[i + 1].startsWith('--') ? process.argv[i + 1] : true);
}
const base = String(arg('base', '')).replace(/\/$/, '');
const locPrefix = arg('locale', '');
const srcPrefix = arg('source', '/');
if (!base || !locPrefix || locPrefix === true) {
  console.error('usage: node browser_checks.js --base http://localhost:8000 --locale /ar/ [--paths /,/pricing/] [--widths 390,1366] [--lang ar] [--dir rtl]');
  process.exit(2);
}
const paths = String(arg('paths', '/')).split(',').map(s => s.trim()).filter(Boolean);
const widths = String(arg('widths', '390,1366')).split(',').map(Number);
const wantLang = arg('lang', null), wantDir = arg('dir', null);
const minWords = Number(arg('min-words', 3));
const shots = arg('shots', null);
const allowExternal = arg('allow-external', false) === true;
const checkSourceText = arg('no-source-text-check', false) !== true;
const allowFile = arg('allow-same', null);
const allowSame = new Set(allowFile ? fs.readFileSync(allowFile, 'utf8').split('\n').map(s => s.replace(/\s+/g, ' ').trim()).filter(Boolean) : []);

// Steps to run on every page before it is measured again, for states that are not
// visible on load. Each entry: a name and a function that gets the Playwright page.
// Example: { name: 'menu', run: async page => { await page.click('#menu-button'); } }
const INTERACTIONS = [];

// Runs inside the page.
function measure() {
  const doc = document.documentElement, vw = doc.clientWidth;
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const shown = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false;
    return el.getClientRects().length > 0;
  };
  const inScroller = el => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX;
      if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') return true;
    }
    return false;
  };
  const wide = [], cut = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (!shown(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    if ((r.right > vw + 1 || r.left < -1) && !inScroller(el) && getComputedStyle(el).position !== 'fixed') {
      wide.push(name(el) + ' sticks out by ' + Math.round(Math.max(r.right - vw, -r.left)) + 'px');
    }
    const cs = getComputedStyle(el);
    if (cs.overflowX === 'visible' && cs.display !== 'inline' && el.scrollWidth - el.clientWidth > 1 && el !== document.body &&
        doc.scrollWidth > doc.clientWidth && !inScroller(el)) {
      wide.push(name(el) + ' holds content ' + (el.scrollWidth - el.clientWidth) + 'px wider than its box');
    }
    if (el.children.length === 0 && el.textContent.trim() && (cs.overflowX === 'hidden' || cs.overflowX === 'clip') &&
        el.scrollWidth - el.clientWidth > 1) {
      cut.push(name(el));
    }
  }
  const texts = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const p = n.parentElement;
    if (!p || p.closest('script, style, noscript, template, code, pre, [translate="no"], .notranslate')) continue;
    if (!shown(p)) continue;
    const t = n.nodeValue.replace(/\s+/g, ' ').trim();
    if (t) texts.push(t);
  }
  for (const el of document.querySelectorAll('[placeholder], [alt], [title], [aria-label]')) {
    if (el.closest('[translate="no"], .notranslate')) continue;
    for (const a of ['placeholder', 'alt', 'title', 'aria-label']) {
      const v = (el.getAttribute(a) || '').replace(/\s+/g, ' ').trim();
      if (v) texts.push(v);
    }
  }
  return {
    lang: doc.getAttribute('lang'), dir: getComputedStyle(document.body).direction,
    overflow: Math.max(0, doc.scrollWidth - doc.clientWidth), wide: wide.slice(0, 15), cut, texts,
  };
}

function words(t) {
  const clean = t.replace(/https?:\/\/\S+|[\w.+-]+@[\w-]+(\.[\w-]+)+|\{\{[^{}]+\}\}|\{\w+\}/g, ' ');
  return (clean.match(/[^\W\d_]{2,}/gu) || []).length;
}

async function visit(browser, path, width, tag) {
  const out = { errors: [], states: {} };
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, reducedMotion: 'reduce', deviceScaleFactor: 1 });
  if (!allowExternal) {
    await ctx.route('**/*', route => {
      const u = route.request().url();
      return (u.startsWith(base) || u.startsWith('data:') || u.startsWith('blob:')) ? route.continue() : route.abort();
    });
  }
  const page = await ctx.newPage();
  page.on('pageerror', e => out.errors.push('script error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/net::|ERR_FAILED|Failed to load resource/.test(m.text())) out.errors.push('console: ' + m.text()); });
  let resp = null;
  try { resp = await page.goto(base + path, { waitUntil: 'load' }); } catch (e) { out.errors.push('cannot open: ' + e.message); }
  if (!resp || resp.status() !== 200) {
    out.errors.push('HTTP ' + (resp ? resp.status() : 'no answer') + ' for ' + path);
    await ctx.close();
    return out;
  }
  await page.evaluate(() => document.fonts && document.fonts.ready);
  await page.waitForTimeout(300);
  out.states.load = await page.evaluate(measure);
  if (shots) {
    fs.mkdirSync(shots, { recursive: true });
    await page.screenshot({ path: `${shots}/${tag}-${width}.png`, fullPage: true, animations: 'disabled' });
  }
  for (const step of INTERACTIONS) {
    try {
      await step.run(page);
      await page.waitForTimeout(300);
      out.states[step.name] = await page.evaluate(measure);
    } catch (e) { out.errors.push('step "' + step.name + '" failed: ' + e.message.split('\n')[0]); }
  }
  await ctx.close();
  return out;
}

(async () => {
  const browser = await chromium.launch();
  let failed = 0, total = 0;
  const say = (ok, label, details) => {
    total++;
    if (!ok) failed++;
    console.log((ok ? 'PASS  ' : 'FAIL  ') + label);
    (details || []).slice(0, 12).forEach(d => console.log('        ' + d));
  };
  const join = (prefix, p) => (prefix.replace(/\/$/, '') + '/' + p.replace(/^\//, '')).replace(/\/{2,}/g, '/');
  for (const p of paths) {
    for (const w of widths) {
      const locPath = join(locPrefix, p), srcPath = join(srcPrefix, p);
      const slug = locPath.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'home';
      const loc = await visit(browser, locPath, w, slug);
      const src = await visit(browser, srcPath, w, 'source-' + slug);
      const label = `${locPath} at ${w}px`;
      say(!loc.errors.length, `${label}: opens without errors`, loc.errors);
      if (!loc.states.load) continue;
      const first = loc.states.load;
      if (wantLang) say(first.lang === wantLang, `${label}: lang is ${wantLang}`, first.lang === wantLang ? [] : ['found ' + first.lang]);
      if (wantDir) say(first.dir === wantDir, `${label}: direction is ${wantDir}`, first.dir === wantDir ? [] : ['found ' + first.dir]);
      for (const [state, m] of Object.entries(loc.states)) {
        const s = (src.states || {})[state] || { cut: [], texts: [] };
        const where = state === 'load' ? label : `${label}, state "${state}"`;
        say(m.overflow === 0, `${where}: no horizontal overflow`, m.overflow ? ['document is ' + m.overflow + 'px wider than the viewport'].concat(m.wide) : []);
        const newCut = m.cut.filter(c => !s.cut.includes(c));
        say(!newCut.length, `${where}: no cut text`, newCut.map(c => c + ' hides part of its text'));
        if (checkSourceText && src.states && src.states[state]) {
          const srcTexts = new Set(s.texts);
          const left = [...new Set(m.texts.filter(t => srcTexts.has(t) && words(t) >= minWords && !allowSame.has(t)))];
          say(!left.length, `${where}: no source text left on screen`, left.map(t => t.slice(0, 90)));
        }
      }
    }
  }
  await browser.close();
  console.log(`\nRESULT: ${total} checks, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})();
