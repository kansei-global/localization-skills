#!/usr/bin/env node
/*
 * test-switcher.js - browser checks for a language switcher built on the reference pattern.
 *
 * Usage:
 *   node test-switcher.js <file-or-url> [--ltr=en] [--rtl=ar] [--widths=1280,375]
 *                         [--param=lang] [--query="set=many"] [--shots=DIR]
 *
 *   <file-or-url>  Path to an HTML file or an http(s) URL of a page that holds the switcher.
 *   --ltr, --rtl   Language codes used for the left-to-right and right-to-left runs.
 *   --param        Query parameter that selects the language on the test page (default: lang).
 *                  For sites with language in the path, pass full URLs and --param=none.
 *   --query        Extra query string added to every URL.
 *   --shots        Folder for screenshots of the open switcher (optional).
 *
 * Needs the "playwright" package with Chromium installed. Makes no network calls of its own.
 * Selectors assume the reference markup: [data-language-switcher], .lsw-btn, .lsw-pop.
 * Exit code 0 when all checks pass, 1 otherwise.
 */
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const target = args.find(a => !a.startsWith('--'));
const opt = (name, def) => { const a = args.find(x => x.startsWith('--' + name + '=')); return a ? a.slice(name.length + 3) : def; };
if (!target) { console.error('Usage: node test-switcher.js <file-or-url> [options]'); process.exit(2); }

const base = /^https?:/.test(target) ? target : 'file://' + path.resolve(target);
const param = opt('param', 'lang');
const extra = opt('query', '');
const widths = opt('widths', '1280,375').split(',').map(Number);
const shots = opt('shots', '');
const runs = [{ dir: 'ltr', lang: opt('ltr', 'en') }, { dir: 'rtl', lang: opt('rtl', 'ar') }];

function urlFor(lang) {
  const q = [];
  if (param !== 'none') q.push(param + '=' + encodeURIComponent(lang));
  if (extra) q.push(extra);
  return q.length ? base + (base.includes('?') ? '&' : '?') + q.join('&') : base;
}

let failed = 0, passed = 0;
function check(label, ok, detail) {
  if (ok) { passed++; console.log('  ok    ' + label); }
  else { failed++; console.log('  FAIL  ' + label + (detail ? '  -> ' + detail : '')); }
}

async function runOne(browser, run, width, reducedMotion) {
  const ctx = await browser.newContext({ viewport: { width, height: 800 }, reducedMotion: reducedMotion ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(urlFor(run.lang));
  console.log(`\n${run.dir.toUpperCase()} (${run.lang}) at ${width}px${reducedMotion ? ', reduced motion' : ''}`);

  const root = page.locator('[data-language-switcher]').first();
  const btn = root.locator('.lsw-btn');
  const pop = root.locator('.lsw-pop');

  check('html dir is ' + run.dir, (await page.evaluate(() => document.documentElement.dir)) === run.dir);
  check('html lang is set', (await page.evaluate(() => document.documentElement.lang)).toLowerCase().startsWith(run.lang.toLowerCase().split('-')[0]));
  const overflow = () => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  check('no horizontal overflow when closed', (await overflow()) <= 0, 'overflow px: ' + (await overflow()));
  check('button is visible', await btn.isVisible());
  check('button starts collapsed', (await btn.getAttribute('aria-expanded')) === 'false');
  check('list starts hidden', await pop.isHidden());
  const box = await btn.boundingBox();
  check('button target is at least 44 by 44', box && box.width >= 43.5 && box.height >= 43.5, box && `${box.width}x${box.height}`);
  const name = await btn.evaluate(b => (b.getAttribute('aria-label') || b.innerText || b.textContent).trim());
  check('button has an accessible name', name.length > 1, name);

  // Keyboard: open, move, close.
  await btn.focus();
  await page.keyboard.press('Enter');
  check('Enter opens the list', (await btn.getAttribute('aria-expanded')) === 'true' && await pop.isVisible());
  const r = await pop.boundingBox();
  check('open list stays inside the viewport', r && r.x >= 0 && r.x + r.width <= width + 0.5, r && `x=${r.x} w=${r.width}`);
  check('no horizontal overflow when open', (await overflow()) <= 0, 'overflow px: ' + (await overflow()));
  await page.waitForTimeout(300);
  if (shots) { fs.mkdirSync(shots, { recursive: true }); await page.screenshot({ path: path.join(shots, `${run.dir}-${width}.png`) }); }

  const info = await pop.evaluate(ul => Array.from(ul.querySelectorAll('a')).map(a => ({
    lang: a.getAttribute('lang'), hreflang: a.getAttribute('hreflang'), href: a.getAttribute('href'),
    current: a.getAttribute('aria-current'), text: a.textContent.trim(), h: a.getBoundingClientRect().height })));
  check('list has at least two languages', info.length >= 2, String(info.length));
  check('every option has lang and hreflang', info.every(i => i.lang && i.hreflang));
  check('every option has a link target', info.every(i => i.href));
  check('exactly one option is marked current', info.filter(i => i.current).length === 1);
  check('current option matches the page language', (info.find(i => i.current) || {}).lang === run.lang);
  check('option targets are at least 44px tall', info.every(i => i.h >= 43.5), JSON.stringify(info.map(i => i.h)));
  check('no flag images or flag emoji', await root.evaluate(n => !n.querySelector('img[src*="flag" i]') && !/[\u{1F1E6}-\u{1F1FF}]/u.test(n.textContent)));

  await page.keyboard.press('Tab');
  check('Tab moves focus to the first option', await page.evaluate(() => !!document.activeElement.closest('.lsw-pop')));
  await page.keyboard.press('Escape');
  check('Escape closes the list', (await btn.getAttribute('aria-expanded')) === 'false' && await pop.isHidden());
  check('Escape returns focus to the button', await btn.evaluate(b => document.activeElement === b));

  await btn.click();
  await page.mouse.click(5, 700);
  check('outside click closes the list', await pop.isHidden());

  await btn.click();
  for (let i = 0; i < info.length + 1; i++) await page.keyboard.press('Tab');
  check('tabbing past the last option closes the list', await pop.isHidden());

  // Switch to another language through the list.
  const other = info.find(i => !i.current);
  await btn.click();
  await Promise.all([page.waitForLoadState('load'), pop.locator(`a[lang="${other.lang}"]`).click()]);
  await page.waitForFunction(l => document.documentElement.lang === l, other.lang, { timeout: 5000 }).catch(() => {});
  check(`choosing ${other.lang} lands on a page in that language`, (await page.evaluate(() => document.documentElement.lang)) === other.lang);
  const greeting = await page.evaluate(() => { const n = document.querySelector('[data-language-switcher]'); return !!n && n.classList.contains('lsw-greeting'); });
  if (reducedMotion) check('no greeting motion with reduced motion', greeting === false);
  else {
    check('greeting shows once after a switch', greeting === true);
    await page.reload();
    check('greeting does not repeat on reload', !(await page.evaluate(() => document.querySelector('[data-language-switcher]').classList.contains('lsw-greeting'))));
  }
  check('no script errors', errors.length === 0, errors.join(' | '));
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  for (const run of runs) for (const w of widths) await runOne(browser, run, w, false);
  await runOne(browser, runs[0], widths[0], true);
  await browser.close();
  console.log(`\n${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
