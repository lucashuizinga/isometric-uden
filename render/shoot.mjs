// Screenshots of the running viewer, for checking and sharing.
//   node render/shoot.mjs <url> <out.png> [width] [height] [wait-ms] [--click "#evening"] [--lang nl] [--bare]
import { chromium } from 'playwright';
const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(`--${name}`); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
const clicks = []; let c; while ((c = opt('click'))) clicks.push(c);
const lang = opt('lang') || 'nl';
const bare = args.includes('--bare'); if (bare) args.splice(args.indexOf('--bare'), 1);
const [url, out, w = '1600', h = '1000', wait = '6000'] = args;
const browser = await chromium.launch({ headless: true, args: ['--use-angle=metal', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1, locale: lang });
page.on('pageerror', (e) => console.error('page error:', e.message));
page.on('console', (m) => m.type() === 'error' && console.error('console:', m.text()));
await page.goto(url);
await page.waitForTimeout(+wait);
for (const sel of clicks) { await page.locator(sel).first().evaluate((el) => el.click()); await page.waitForTimeout(2500); }
if (bare) { await page.addStyleTag({ content: 'body > *:not(#map){display:none!important}' }); await page.waitForTimeout(500); }
await page.screenshot({ path: out });
await browser.close();
console.log(`wrote ${out}`);
