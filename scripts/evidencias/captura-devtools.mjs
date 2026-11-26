// Abre Chrome (con interfaz) con DevTools acoplado y el panel Console seleccionado,
// carga la app en un viewport móvil y hace una captura de pantalla del escritorio
// (la única forma de que salga el propio DevTools en la imagen).
// Uso: node scripts/evidencias/captura-devtools.mjs <url> <salida.png> [panel]
import { chromium, devices } from '@playwright/test';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';

const [url = 'http://localhost:8110/home', out = 'evidence/capturas/t2-devtools-consola.png', panel = 'console'] =
  process.argv.slice(2);
const outPath = resolve(out);
mkdirSync(dirname(outPath), { recursive: true });

const W = 1500;
const H = 950;
const profile = mkdtempSync(join(tmpdir(), 'lt-devtools-'));
mkdirSync(join(profile, 'Default'), { recursive: true });
writeFileSync(
  join(profile, 'Default', 'Preferences'),
  JSON.stringify({
    devtools: {
      preferences: {
        currentDockState: '"right"',
        'panel-selectedTab': `"${panel}"`,
        'panel-selected-tab': `"${panel}"`,
        'disable-locale-info-bar': 'true',
        'emulation.show-device-mode': 'true',
        'emulation.showDeviceMode': 'true',
        'emulation.device-mode-value': '{"device":"Pixel 7","orientation":"vertical","mode":"default"}',
        'emulation.device-width': '412',
        'emulation.device-height': '915',
        'emulation.device-scale': '1',
        'inspector-view.split-view-state': '{"vertical":{"size":700}}',
        'InspectorView.splitViewState': '{"vertical":{"size":700}}',
      },
    },
  }),
);

const pixel = devices['Pixel 7'];
const ctx = await chromium.launchPersistentContext(profile, {
  channel: 'chrome',
  headless: false,
  viewport: null,
  userAgent: pixel.userAgent,
  locale: 'es-ES',
  ignoreDefaultArgs: ['--no-sandbox'],
  args: ['--auto-open-devtools-for-tabs', `--window-size=${W},${H}`, '--window-position=0,0', '--force-device-scale-factor=1'],
});
const page = ctx.pages()[0] ?? (await ctx.newPage());
await page.goto(url);
await page.waitForSelector('[data-testid=package-card]');
await page.bringToFront();
await page.waitForTimeout(4000);

const ps = `Add-Type -AssemblyName System.Drawing;
$b = New-Object System.Drawing.Bitmap ${W}, ${H};
$g = [System.Drawing.Graphics]::FromImage($b);
$g.CopyFromScreen(0, 0, 0, 0, $b.Size);
$b.Save('${outPath.replace(/'/g, "''")}', [System.Drawing.Imaging.ImageFormat]::Png);`;
execFileSync('powershell', ['-NoProfile', '-Command', ps]);
await ctx.close();
console.log('Captura guardada en', outPath);
