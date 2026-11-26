// Capturas del despliegue en Vercel (producción) y de su informe Lighthouse.
// Uso: node scripts/evidencias/capturas-vercel.mjs <url-produccion>
import { chromium, devices } from '@playwright/test';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const ROOT = resolve(import.meta.dirname, '..', '..');
const OUT = resolve(ROOT, 'evidence', 'capturas');
const url = process.argv[2] ?? 'https://logitrack-express-sooty.vercel.app/home';

const browser = await chromium.launch({ channel: 'chrome' });
const ctx = await browser.newContext({ ...devices['Pixel 7'], locale: 'es-ES' });
const page = await ctx.newPage();
await page.goto(url);
await page.waitForSelector('[data-testid=package-card]');
await page.waitForTimeout(800);
await page.screenshot({ path: resolve(OUT, 'vercel-produccion.png') });
await ctx.close();

const p = await browser.newPage({ viewport: { width: 1200, height: 900 } });
await p.goto(pathToFileURL(resolve(ROOT, 'evidence/vercel/lighthouse-produccion.report.html')).href);
await p.waitForSelector('.lh-gauge__percentage', { state: 'attached' });
await p.waitForTimeout(1500);
await p.screenshot({ path: resolve(OUT, 'vercel-lighthouse.png'), clip: { x: 0, y: 0, width: 1200, height: 560 } });
await browser.close();
console.log('OK');
