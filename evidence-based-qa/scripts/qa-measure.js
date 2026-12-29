#!/usr/bin/env node
/*
 * qa-measure.js - measure pages in a real browser and save the evidence.
 *
 * For every URL at every width it records: HTTP status, console errors, page
 * errors, failed requests, horizontal overflow (with the elements that cause
 * it), broken images, links with no real target, the state of the selectors
 * you name (count, size, position, visible, in viewport, covered), the page
 * language and direction, and a screenshot.
 *
 * Usage:
 *   node qa-measure.js --url http://localhost:8080/ --url http://localhost:8080/pricing/ \
 *        --widths 1366,390,320 --out qa-out
 *   node qa-measure.js --urls urls.txt --selectors "h1,form,.cta,#send" --out qa-after \
 *        --compare qa-before/results.json
 *
 * Options:
 *   --url URL            A page to measure. Repeat for more pages.
 *   --urls FILE          Text file with one URL per line (# starts a comment).
 *   --widths LIST        Viewport widths in CSS pixels. Default: 1366,390,320.
 *   --height N           Viewport height. Default: 800.
 *   --out DIR            Output folder for results.json, report.md and screenshots. Default: qa-out.
 *   --selectors LIST     Comma separated CSS selectors that must be present and visible.
 *   --expect-dir DIR     Expected text direction of <html>: ltr or rtl.
 *   --expect-lang CODE   Expected lang attribute of <html>, for example en or ar.
 *   --wait MS            Extra wait after load before measuring. Default: 500.
 *   --timeout MS         Navigation timeout. Default: 30000.
 *   --check-links        Also request each same-origin link once (GET, no body) and record its status.
 *   --max-links N        Upper limit for --check-links per run. Default: 60.
 *   --block-external     Abort every request that does not go to the host of the page under test.
 *                        Use it on local builds so that no analytics or third-party call is made.
 *   --viewport-only      Screenshot the viewport instead of the full page.
 *   --compare FILE       A results.json from an earlier run. Problems are then marked NEW or
 *                        EXISTING, fixed ones are listed, and the exit code is 1 only for NEW ones.
 *                        Use the same URLs, widths and selectors in both runs.
 *   --help               Show this text.
 *
 * Exit code: 0 no problems (or no new problems with --compare), 1 problems found, 2 usage error.
 *
 * Requires Node 18 or newer and the "playwright" package with a Chromium build.
 * The script only opens the URLs you give it. It submits nothing, fills nothing
 * and sends its results nowhere. Everything is written to the output folder.
 */
'use strict';
const fs = require('fs');
const path = require('path');

function parseArgs(argv) {
  const o = { urls: [], widths: [1366, 390, 320], height: 800, out: 'qa-out', selectors: [], wait: 500, timeout: 30000, maxLinks: 60 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) usage(`Missing value for ${a}`);
      return argv[++i];
    };
    if (a === '--url') o.urls.push(next());
    else if (a === '--urls') {
      const file = next();
      if (!fs.existsSync(file)) usage(`File not found: ${file}`);
      fs.readFileSync(file, 'utf8').split(/\r?\n/).map(s => s.trim()).filter(s => s && !s.startsWith('#')).forEach(u => o.urls.push(u));
    } else if (a === '--widths') o.widths = next().split(',').map(s => parseInt(s.trim(), 10)).filter(n => n > 0);
    else if (a === '--height') o.height = parseInt(next(), 10);
    else if (a === '--out') o.out = next();
    else if (a === '--selectors') o.selectors = next().split(',').map(s => s.trim()).filter(Boolean);
    else if (a === '--expect-dir') o.expectDir = next().toLowerCase();
    else if (a === '--expect-lang') o.expectLang = next().toLowerCase();
    else if (a === '--wait') o.wait = parseInt(next(), 10);
    else if (a === '--timeout') o.timeout = parseInt(next(), 10);
    else if (a === '--check-links') o.checkLinks = true;
    else if (a === '--max-links') o.maxLinks = parseInt(next(), 10);
    else if (a === '--block-external') o.blockExternal = true;
    else if (a === '--viewport-only') o.viewportOnly = true;
    else if (a === '--compare') o.compare = next();
    else if (a === '--help' || a === '-h') { printHelp(); process.exit(0); }
    else usage(`Unknown option: ${a}`);
  }
  if (!o.urls.length) usage('Give at least one --url or a --urls file.');
  if (!o.widths.length) usage('No valid widths.');
  if (o.compare && !fs.existsSync(o.compare)) usage(`Compare file not found: ${o.compare}`);
  return o;
}
function printHelp() {
  const src = fs.readFileSync(__filename, 'utf8');
  const m = src.match(/\/\*([\s\S]*?)\*\//);
  console.log(m ? m[1].replace(/^ \* ?/gm, '').trim() : 'See the header of this file.');
}
function usage(msg) { console.error(`${msg}\nRun with --help for usage.`); process.exit(2); }

function slug(url) {
  const u = new URL(url);
  const s = (u.host + u.pathname + (u.search || '')).replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  return s.slice(0, 80) || 'page';
}

// Runs inside the page. Returns plain data only.
function measureInPage(selectors) {
  const doc = document.documentElement;
  const vw = doc.clientWidth;
  const vh = window.innerHeight;
  const describe = el => {
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    const cls = (el.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 3);
    if (cls.length) s += '.' + cls.join('.');
    return s;
  };
  const round = r => ({ x: Math.round(r.left), y: Math.round(r.top), width: Math.round(r.width), height: Math.round(r.height) });
  const rendered = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };

  // Horizontal overflow of the page itself.
  const scrollWidth = Math.max(doc.scrollWidth, document.body ? document.body.scrollWidth : 0);
  const overflowPx = Math.max(0, scrollWidth - vw);
  const offenders = [];
  if (overflowPx > 1) {
    const clippedByAncestor = el => {
      for (let p = el.parentElement; p && p !== document.body && p !== doc; p = p.parentElement) {
        const ox = getComputedStyle(p).overflowX;
        if (ox !== 'visible') {
          const pr = p.getBoundingClientRect();
          if (pr.right <= vw + 1 && pr.left >= -1) return true;
        }
      }
      return false;
    };
    const all = Array.from(document.body ? document.body.querySelectorAll('*') : []);
    const wide = all.filter(el => {
      if (!rendered(el)) return false;
      const r = el.getBoundingClientRect();
      return (r.right > vw + 1 || r.left < -1) && !clippedByAncestor(el);
    });
    // Keep the deepest offenders: the element itself is usually the cause, not its wrappers.
    const set = new Set(wide);
    for (const el of wide) {
      let hasWideChild = false;
      for (const c of el.children) if (set.has(c)) { hasWideChild = true; break; }
      if (!hasWideChild) {
        const r = el.getBoundingClientRect();
        offenders.push({ element: describe(el), bounds: round(r), beyondRightPx: Math.max(0, Math.round(r.right - vw)), beyondLeftPx: Math.max(0, Math.round(-r.left)) });
      }
    }
    offenders.sort((a, b) => (b.beyondRightPx + b.beyondLeftPx) - (a.beyondRightPx + a.beyondLeftPx));
  }

  // Named selectors.
  const selectorResults = selectors.map(sel => {
    let nodes;
    try { nodes = Array.from(document.querySelectorAll(sel)); }
    catch (e) { return { selector: sel, error: 'invalid selector' }; }
    if (!nodes.length) return { selector: sel, count: 0 };
    const el = nodes.find(rendered) || nodes[0];
    const r = el.getBoundingClientRect();
    const isRendered = rendered(el);
    const res = {
      selector: sel, count: nodes.length, element: describe(el), bounds: round(r), rendered: isRendered,
      inViewport: r.bottom > 0 && r.top < vh && r.right > 0 && r.left < vw,
      cutOffHorizontally: isRendered && (r.right > vw + 1 || r.left < -1),
      text: (el.innerText || el.value || '').trim().replace(/\s+/g, ' ').slice(0, 80),
    };
    if (isRendered) {
      // Is something else drawn on top of its centre? Scroll it into view first.
      el.scrollIntoView({ block: 'center', inline: 'nearest' });
      const r2 = el.getBoundingClientRect();
      const cx = Math.min(Math.max(r2.left + r2.width / 2, 0), vw - 1);
      const cy = Math.min(Math.max(r2.top + r2.height / 2, 0), vh - 1);
      const top = document.elementFromPoint(cx, cy);
      if (top && top !== el && !el.contains(top) && !top.contains(el)) res.coveredBy = describe(top);
      window.scrollTo(0, 0);
    }
    return res;
  });

  // Images that finished loading with no pixels.
  const brokenImages = Array.from(document.images)
    .filter(img => img.complete && img.naturalWidth === 0 && (img.currentSrc || img.getAttribute('src')))
    .map(img => img.currentSrc || img.getAttribute('src')).slice(0, 20);

  // Links.
  const anchors = Array.from(document.querySelectorAll('a'));
  const deadLinks = anchors.filter(a => {
    const h = (a.getAttribute('href') || '').trim();
    return rendered(a) && (h === '' || h === '#' || /^javascript:/i.test(h)) && !a.getAttribute('role');
  }).map(a => ({ text: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0, 60), href: a.getAttribute('href') })).slice(0, 30);
  const sameOriginLinks = Array.from(new Set(anchors.map(a => a.href).filter(h => {
    try { const u = new URL(h); return u.origin === location.origin && /^https?:$/.test(u.protocol); } catch (e) { return false; }
  }).map(h => h.split('#')[0])));

  return {
    title: document.title, lang: (doc.getAttribute('lang') || '').toLowerCase(), dir: (doc.getAttribute('dir') || getComputedStyle(doc).direction || '').toLowerCase(),
    viewportWidth: vw, scrollWidth, overflowPx, offenders: offenders.slice(0, 10),
    selectors: selectorResults, brokenImages, deadLinks, linkCount: anchors.length, sameOriginLinks,
  };
}

function problemsOf(r, opts) {
  const p = [];
  const add = (type, detail) => p.push({ type, detail });
  if (r.navigationError) add('navigation', r.navigationError);
  if (r.status && r.status >= 400) add('http-status', String(r.status));
  if (r.overflowPx > 1) add('overflow', `${r.overflowPx}px wider than the viewport${r.offenders.length ? ', first cause ' + r.offenders[0].element : ''}`);
  for (const e of r.consoleErrors || []) add('console-error', e);
  for (const e of r.pageErrors || []) add('page-error', e);
  for (const e of r.failedRequests || []) add('failed-request', e);
  for (const e of r.brokenImages || []) add('broken-image', e);
  for (const l of r.deadLinks || []) add('link-without-target', `"${l.text}" href="${l.href === null ? '' : l.href}"`);
  for (const l of r.linkStatuses || []) if (l.status === 0 || l.status >= 400) add('link-status', `${l.url} returned ${l.status || l.error}`);
  for (const s of r.selectors || []) {
    if (s.error) add('selector', `${s.selector}: ${s.error}`);
    else if (!s.count) add('selector-missing', s.selector);
    else if (!s.rendered) add('selector-not-visible', s.selector);
    else {
      if (s.cutOffHorizontally) add('selector-cut-off', s.selector);
      if (s.coveredBy) add('selector-covered', `${s.selector} is covered by ${s.coveredBy}`);
    }
  }
  if (opts.expectDir && r.dir !== undefined && r.dir !== opts.expectDir) add('direction', `expected ${opts.expectDir}, found ${r.dir || 'none'}`);
  if (opts.expectLang && r.lang !== undefined && !String(r.lang).startsWith(opts.expectLang)) add('language', `expected ${opts.expectLang}, found ${r.lang || 'none'}`);
  return p;
}
const keyOf = (r, p) => `${r.url} @${r.width} ${p.type}: ${p.detail}`;

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  let chromium;
  try { ({ chromium } = require('playwright')); }
  catch (e) { console.error('The "playwright" package was not found. Install it with: npm install playwright && npx playwright install chromium'); process.exit(2); }

  fs.mkdirSync(opts.out, { recursive: true });
  const browser = await chromium.launch();
  const results = [];
  const linkCache = new Map();
  let linksChecked = 0;

  for (const url of opts.urls) {
    let host;
    try { host = new URL(url).host; } catch (e) { usage(`Not a valid URL: ${url}`); }
    for (const width of opts.widths) {
      const context = await browser.newContext({ viewport: { width, height: opts.height } });
      const page = await context.newPage();
      const r = { url, width, consoleErrors: [], pageErrors: [], failedRequests: [], blockedRequests: 0 };
      if (opts.blockExternal) {
        await page.route('**/*', route => {
          let h = '';
          try { h = new URL(route.request().url()).host; } catch (e) { /* data: and similar */ }
          if (h && h !== host) { r.blockedRequests++; return route.abort(); }
          return route.continue();
        });
      }
      page.on('console', m => { if (m.type() === 'error') r.consoleErrors.push(m.text().slice(0, 300)); });
      page.on('pageerror', e => r.pageErrors.push(String(e.message || e).slice(0, 300)));
      page.on('requestfailed', req => {
        let h = '';
        try { h = new URL(req.url()).host; } catch (e) { /* ignore */ }
        if (opts.blockExternal && h && h !== host) return; // blocked on purpose
        r.failedRequests.push(`${req.url().slice(0, 200)} (${(req.failure() || {}).errorText || 'failed'})`);
      });
      page.on('response', res => {
        if (res.status() >= 400 && res.url() !== url) r.failedRequests.push(`${res.url().slice(0, 200)} (HTTP ${res.status()})`);
      });
      try {
        const resp = await page.goto(url, { waitUntil: 'load', timeout: opts.timeout });
        r.status = resp ? resp.status() : 0;
        r.finalUrl = page.url();
        await page.waitForTimeout(opts.wait);
        Object.assign(r, await page.evaluate(measureInPage, opts.selectors));
        // A browser logs a generic console line for every failed resource. The request list already has it.
        r.consoleErrors = r.consoleErrors.filter(t => !/^Failed to load resource/.test(t));
        r.screenshot = `${slug(url)}-${width}.png`;
        await page.screenshot({ path: path.join(opts.out, r.screenshot), fullPage: !opts.viewportOnly });
        if (opts.checkLinks) {
          r.linkStatuses = [];
          for (const link of r.sameOriginLinks) {
            if (!linkCache.has(link)) {
              if (linksChecked >= opts.maxLinks) continue;
              linksChecked++;
              try { const lr = await context.request.get(link, { timeout: opts.timeout, maxRedirects: 5 }); linkCache.set(link, { url: link, status: lr.status() }); }
              catch (e) { linkCache.set(link, { url: link, status: 0, error: String(e.message || e).split('\n')[0].slice(0, 120) }); }
            }
            r.linkStatuses.push(linkCache.get(link));
          }
        }
      } catch (e) {
        r.navigationError = String(e.message || e).split('\n')[0].slice(0, 300);
      }
      delete r.sameOriginLinks;
      r.problems = problemsOf(r, opts);
      results.push(r);
      await context.close();
    }
  }
  await browser.close();

  // Compare with an earlier run.
  let fixed = [];
  if (opts.compare) {
    const before = JSON.parse(fs.readFileSync(opts.compare, 'utf8'));
    // Only problems that this run could have found again count as fixed: same page, same
    // width, and for selector and link checks the same scope.
    const measured = new Set(results.map(r => `${r.url} @${r.width}`));
    const inScope = p => {
      if (p.type === 'link-status') return Boolean(opts.checkLinks);
      if (p.type.startsWith('selector')) return opts.selectors.some(sel => p.detail === sel || p.detail.startsWith(sel + ' ') || p.detail.startsWith(sel + ':'));
      if (p.type === 'direction') return Boolean(opts.expectDir);
      if (p.type === 'language') return Boolean(opts.expectLang);
      return true;
    };
    const oldKeys = new Set();
    const oldComparable = new Set();
    for (const br of before.results || []) for (const p of br.problems || []) {
      oldKeys.add(keyOf(br, p));
      if (measured.has(`${br.url} @${br.width}`) && inScope(p)) oldComparable.add(keyOf(br, p));
    }
    const newKeys = new Set();
    for (const r of results) for (const p of r.problems) { const k = keyOf(r, p); newKeys.add(k); p.state = oldKeys.has(k) ? 'EXISTING' : 'NEW'; }
    fixed = Array.from(oldComparable).filter(k => !newKeys.has(k));
  }

  const total = results.reduce((n, r) => n + r.problems.length, 0);
  const totalNew = opts.compare ? results.reduce((n, r) => n + r.problems.filter(p => p.state === 'NEW').length, 0) : total;
  const summary = {
    generated: new Date().toISOString(), widths: opts.widths, urls: opts.urls, selectors: opts.selectors,
    checks: results.length, problems: total, newProblems: opts.compare ? totalNew : null, fixedProblems: opts.compare ? fixed : null,
    linkCheck: opts.checkLinks ? { requested: linksChecked, limit: opts.maxLinks } : null, externalRequestsBlocked: Boolean(opts.blockExternal),
  };
  fs.writeFileSync(path.join(opts.out, 'results.json'), JSON.stringify({ summary, results }, null, 2));

  // Human readable output.
  const lines = [];
  lines.push('# QA Measurement', '', `Generated: ${summary.generated}`, `Widths: ${opts.widths.join(', ')}`, `Selectors: ${opts.selectors.join(', ') || 'none'}`, '');
  lines.push('| Result | Page | Width | Status | Overflow px | Console | Page errors | Failed requests | Screenshot |', '|---|---|---|---|---|---|---|---|---|');
  for (const r of results) {
    lines.push(`| ${r.problems.length ? 'FAIL' : 'ok'} | ${r.url} | ${r.width} | ${r.status || 'none'} | ${r.overflowPx === undefined ? 'n/a' : r.overflowPx} | ${r.consoleErrors.length} | ${r.pageErrors.length} | ${r.failedRequests.length} | ${r.screenshot || 'none'} |`);
  }
  lines.push('', '## Problems', '');
  if (!total) lines.push('None found by these measurements.');
  for (const r of results) for (const p of r.problems) lines.push(`- ${p.state ? '[' + p.state + '] ' : ''}${r.url} at ${r.width}: ${p.type}: ${p.detail}`);
  if (opts.compare) { lines.push('', '## Fixed Since The Earlier Run', ''); lines.push(...(fixed.length ? fixed.map(k => `- ${k}`) : ['None.'])); }
  if (results.some(r => r.selectors && r.selectors.length)) {
    lines.push('', '## Selectors', '', '| Page | Width | Selector | Count | Visible | Bounds x,y,w,h | Covered by |', '|---|---|---|---|---|---|---|');
    for (const r of results) for (const s of r.selectors || []) {
      const b = s.bounds ? `${s.bounds.x},${s.bounds.y},${s.bounds.width},${s.bounds.height}` : '';
      lines.push(`| ${r.url} | ${r.width} | \`${s.selector}\` | ${s.count || 0} | ${s.rendered ? 'yes' : 'no'} | ${b} | ${s.coveredBy || ''} |`);
    }
  }
  lines.push('', '## Not Covered By This Script', '', '- Whether the page looks right. Open every screenshot.', '- Forms, logged-in states, hover and focus states, anything behind a click.', '- Whether a link leads to the page its text promises. Only the status is checked, and only with --check-links.', '- Real devices and browsers other than Chromium.', '');
  fs.writeFileSync(path.join(opts.out, 'report.md'), lines.join('\n'));

  for (const r of results) {
    console.log(`${r.problems.length ? 'FAIL' : 'ok  '}  ${String(r.width).padStart(4)}  ${r.status || '---'}  ${r.url}${r.problems.length ? '  <- ' + r.problems.length + ' problem(s)' : ''}`);
    for (const p of r.problems) console.log(`        ${p.state ? '[' + p.state + '] ' : ''}${p.type}: ${p.detail}`);
  }
  if (opts.compare) {
    console.log(`\nFixed since the earlier run: ${fixed.length}`);
    for (const k of fixed) console.log(`        ${k}`);
  }
  console.log(`\n${results.length} check(s), ${total} problem(s)${opts.compare ? `, ${totalNew} new` : ''}. Output: ${path.resolve(opts.out)}`);
  if (opts.checkLinks && linksChecked >= opts.maxLinks) console.log(`Link check stopped at the limit of ${opts.maxLinks}. Raise --max-links to check more.`);
  process.exit((opts.compare ? totalNew : total) ? 1 : 0);
}

main().catch(e => { console.error(e); process.exit(2); });
