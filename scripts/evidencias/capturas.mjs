// Genera las capturas de evidencia de la memoria con Chrome real (Playwright, canal "chrome").
// Requisitos: `ionic serve` en :8110, `vite preview` en :4173 y `docker compose up -d`.
// Uso: node scripts/evidencias/capturas.mjs
import { chromium, devices } from '@playwright/test';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const ROOT = resolve(import.meta.dirname, '..', '..');
const OUT = resolve(ROOT, 'evidence', 'capturas');
mkdirSync(OUT, { recursive: true });

const DEV = 'http://localhost:8110/home';
const S3 = 'http://logitrack-express.s3-website.localhost.localstack.cloud:4566/';
const NGINX = 'http://localhost:8080/home';

const browser = await chromium.launch({ channel: 'chrome' });
const consoleLog = [];

async function mobilePage() {
  const ctx = await browser.newContext({ ...devices['Pixel 7'], locale: 'es-ES' });
  const page = await ctx.newPage();
  page.on('console', (m) => consoleLog.push({ type: m.type(), text: m.text() }));
  return page;
}
const shot = (page, name, opts = {}) => page.screenshot({ path: resolve(OUT, `${name}.png`), ...opts });
const settle = (page) => page.waitForTimeout(600);

// ---------- Terminal: salida REAL de los comandos, renderizada como consola ----------
async function terminal(name, title, file) {
  const text = readFileSync(resolve(ROOT, file), 'utf8').replace(/\r/g, '');
  const esc = text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const html = `<!doctype html><meta charset="utf-8"><style>
    body{margin:0;background:#0c0c0c;font:13px/1.45 Consolas,'Cascadia Mono',monospace;color:#cccccc}
    .bar{background:#1f1f1f;color:#ddd;font:12px 'Segoe UI',sans-serif;padding:8px 14px;border-bottom:1px solid #333}
    pre{margin:0;padding:12px 16px;white-space:pre-wrap;word-break:break-all}
    pre b{color:#f9f1a5;font-weight:normal}</style>
    <div class="bar">${title}</div><pre>${esc.replace(/^(PS .*?&gt;)(.*)$/gm, '<b>$1</b>$2')}</pre>`;
  const page = await browser.newPage({ viewport: { width: 1100, height: 400 } });
  await page.setContent(html);
  await shot(page, name, { fullPage: true });
  await page.close();
}

await terminal('t1-terminal-ionic-start', 'Windows PowerShell — ionic start', 'evidence/tarea1/term-ionic-start-resumen.txt');
await terminal('t1-terminal-tsc-vitest', 'Windows PowerShell — tsc --noEmit + vitest', 'evidence/tarea1/term-tsc-vitest.txt');
await terminal('t1-terminal-build', 'Windows PowerShell — npm run build', 'evidence/tarea1/term-build.txt');
await terminal('devops-terminal-docker', 'Windows PowerShell — Docker + LocalStack', 'evidence/devops/term-docker.txt');

// ---------- T1: ionic serve en navegador (escritorio) ----------
{
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  await page.goto(DEV);
  await page.waitForSelector('[data-testid=package-card]');
  await settle(page);
  await shot(page, 't1-ionic-serve-escritorio');
  await page.close();
}

// ---------- T2: vista móvil (Pixel 7) ----------
const page = await mobilePage();
await page.goto(DEV);
await page.waitForSelector('[data-testid=package-card]');
await settle(page);
await shot(page, 't2-movil-lista');

// Filtro de prioridad: Crítica
await page.locator('ion-select').click();
await page.locator('ion-popover ion-radio', { hasText: 'Crítica' }).click();
await settle(page);
await shot(page, 't2-movil-filtro-critica');

// Volver a "Todas" y probar la búsqueda
await page.locator('ion-select').click();
await page.locator('ion-popover ion-radio', { hasText: 'Todas' }).click();
await settle(page);
const search = page.locator('ion-searchbar input');
await search.fill('c3d4');
await settle(page);
await shot(page, 't2-movil-busqueda');
await search.fill('ZZZZ');
await settle(page);
await shot(page, 't2-movil-estado-vacio');
await search.fill('');
await settle(page);

// Opciones deslizables (ion-item-sliding abierto)
await page.evaluate(() => document.querySelectorAll('ion-item-sliding')[3]?.open('end'));
await settle(page);
await shot(page, 't2-movil-item-sliding');
await page.evaluate(() => document.querySelectorAll('ion-item-sliding')[3]?.close());
await settle(page);

// ---------- T3: antes / después de pulsar "Inspeccionado" en LTK-G7H8-ES ----------
const card = page.locator('[data-testid=package-card]', { hasText: 'LTK-G7H8-ES' });
await card.scrollIntoViewIfNeeded();
await shot(page, 't3-antes');
await card.getByRole('button', { name: 'Marcar LTK-G7H8-ES como inspeccionado' }).click();
await settle(page);
await shot(page, 't3-despues');

// ---------- T4: foco de teclado visible ----------
await page.reload();
await page.waitForSelector('[data-testid=package-card]');
await settle(page);
for (let i = 0; i < 4; i++) await page.keyboard.press('Tab');
await settle(page);
await shot(page, 't4-foco-teclado');
await page.context().close();

// ---------- T4: informes Lighthouse (HTML real generado por Lighthouse 12) ----------
for (const [name, file] of [
  ['t4-lighthouse-inicial', 'evidence/tarea4/lighthouse-inicial.report.html'],
  ['t4-lighthouse-final', 'evidence/tarea4/lighthouse-final.report.html'],
]) {
  const p = await browser.newPage({ viewport: { width: 1200, height: 900 } });
  await p.goto(pathToFileURL(resolve(ROOT, file)).href);
  await p.waitForSelector('.lh-gauge__percentage', { state: 'attached' });
  await p.waitForTimeout(1500);
  await shot(p, `${name}-puntuacion`, { clip: { x: 0, y: 0, width: 1200, height: 560 } });
  const failed = p.locator('.lh-category .lh-clump--failed, .lh-category .lh-audit-group--a11y-names-labels').first();
  if (name.endsWith('inicial')) {
    for (const id of ['button-name', 'color-contrast', 'meta-viewport']) {
      const audit = p.locator(`#${id}`);
      if (await audit.count()) {
        await audit.locator('summary').first().click();
        const box = await audit.boundingBox();
        if (box) {
          await audit.scrollIntoViewIfNeeded();
          const b = (await audit.boundingBox()) ?? box;
          // Recorte a 640 px: basta con la descripción y los primeros elementos que fallan.
          await p.screenshot({
            path: resolve(OUT, `${name}-${id}.png`),
            clip: { x: b.x, y: b.y, width: b.width, height: Math.min(b.height, 640) },
          });
        }
      }
    }
  } else if (await failed.count()) {
    await failed.screenshot({ path: resolve(OUT, `${name}-detalle.png`) });
  }
  await p.close();
}

// ---------- DevOps: sitio servido por nginx (Docker) y por S3 emulado (LocalStack) ----------
for (const [name, url] of [
  ['devops-nginx-docker', NGINX],
  ['devops-s3-localstack', S3],
]) {
  const p = await mobilePage();
  await p.goto(url);
  await p.waitForSelector('[data-testid=package-card]');
  await settle(p);
  await shot(p, name);
  await p.context().close();
}

writeFileSync(resolve(ROOT, 'evidence', 'tarea2', 'consola-playwright.json'), JSON.stringify(consoleLog, null, 2));
await browser.close();
console.log('Capturas generadas en', OUT);
console.log('Mensajes de consola por tipo:', consoleLog.reduce((a, m) => ({ ...a, [m.type]: (a[m.type] ?? 0) + 1 }), {}));
