// Captura de una ejecución del pipeline CI/CD en GitHub Actions (página pública del repositorio).
// Uso: node scripts/evidencias/captura-ci.mjs <url-de-la-ejecucion>
import { chromium } from '@playwright/test';
import { resolve } from 'node:path';

const ROOT = resolve(import.meta.dirname, '..', '..');
const OUT = resolve(ROOT, 'evidence', 'capturas', 'ci-github-actions.png');
const url = process.argv[2];
if (!url) throw new Error('Falta la URL de la ejecución de GitHub Actions');

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, locale: 'es-ES', colorScheme: 'light' });
await page.goto(url, { waitUntil: 'networkidle' });
await page.waitForTimeout(1500);
await page.screenshot({ path: OUT });
await browser.close();
console.log(OUT);
