# Tarea 4 — Auditoría WCAG 2.1 AA (LogiTrack Express)

Herramienta: Lighthouse 12.8.2 (categoría *accessibility*, emulación móvil) sobre el build de producción servido con `vite preview` en `http://localhost:4173/home`.

| Ejecución | Commit | Puntuación | Informe |
|---|---|---|---|
| Inicial | etiqueta `t3-antes-a11y` (tras T2/T3) | **84 / 100** | `lighthouse-inicial.report.json` / `.html` |
| Final | rama `feature/t4-accesibilidad` + `feature/build-chunks` | **100 / 100** (además: Best Practices 100, SEO 100, Performance 81 en móvil simulado) | `lighthouse-final.report.json` / `.html` |

## Tabla comparativa

| # | Problema detectado | Origen | Criterio WCAG 2.1 | Antes | Solución implementada | Archivo |
|---|---|---|---|---|---|---|
| 1 | Botones de solo icono sin nombre accesible (12 `<button>` nativos dentro de `ion-button` / `ion-item-option`) | Lighthouse `button-name` | **4.1.2 Nombre, función, valor** (A) | El lector anunciaba sólo «botón» | `aria-label` descriptivo con el código del paquete («Marcar LTK-A1B2-ES como inspeccionado») e `aria-hidden="true"` en el `IonIcon` | `src/components/PackageCard.tsx`, `src/pages/Home.tsx` |
| 2 | Contraste insuficiente en texto secundario e insignias | Lighthouse `color-contrast` | **1.4.3 Contraste mínimo** (AA) | 2.67:1 – 3.68:1 (p. ej. `#7f8c8d` sobre `#34495e` = 2.67:1) | Paleta nueva: texto blanco sobre fondos oscuros saturados (6.54:1 – 9.08:1); texto secundario `#b8c0cc` (9.09:1) | `src/components/PackageCard.css`, `src/theme/variables.css` |
| 3 | Zoom bloqueado en móvil | Lighthouse `meta-viewport` | **1.4.4 Cambio de tamaño del texto** (AA) | `maximum-scale=1.0, user-scalable=no` | Se eliminan ambos atributos del `<meta name="viewport">` | `index.html` |
| 4 | Idioma del documento incorrecto | Revisión manual | **3.1.1 Idioma de la página** (A) | `<html lang="en">` con contenido en español | `<html lang="es">` | `index.html` |
| 5 | Foco de teclado poco visible en fondo oscuro | Revisión manual | **2.4.7 Foco visible** (AA) | Anillo por defecto casi invisible sobre `#1e1e1e` | Contorno de 3 px `#ffd54f` (11.8:1), también dentro del Shadow DOM (`::part(native)`) | `src/theme/variables.css` |
| 6 | El resultado del filtro no se anunciaba | Revisión manual | **4.1.3 Mensajes de estado** (AA) | Cambio silencioso de la lista | Región `role="status"` + `aria-live="polite"` con el número de paquetes visibles | `src/pages/Home.tsx` |
| 7 | Bordes de estado poco visibles | Revisión manual | **1.4.11 Contraste no textual** (AA) | `#3d5a80` sobre `#1e1e1e` (2.6:1) | Bordes `#64a8ff` / `#66bb6a` / `#ef5350` (≥ 4.78:1) | `src/components/PackageCard.css` |
| 8 | Animaciones sin control de movimiento | Revisión manual (ergonomía) | **2.3.3 Animación desde interacciones** (AAA, buena práctica) | Siempre animado | `setupIonicReact({ animated: false })` si `prefers-reduced-motion: reduce` + media query CSS | `src/App.tsx`, `src/theme/variables.css` |
| 9 | Objetivos táctiles pequeños para uso con guantes | Revisión manual (ergonomía) | **2.5.5 / 2.5.8 Tamaño del objetivo** | ~36 px | Botones de acción de 48 × 48 px | `src/components/PackageCard.css` |

El estado del paquete nunca depende sólo del color: cada insignia lleva texto («En tránsito», «Inspeccionado», «Rechazado»), lo que cumple **1.4.1 Uso del color**.

## Verificación

```bash
npm run build
npx vite preview --port 4173
npx lighthouse@12 http://localhost:4173/home --only-categories=accessibility \
  --output=json --output=html --output-path=./evidence/tarea4/lighthouse-final \
  --form-factor=mobile --screenEmulation.mobile --chrome-flags="--headless=new"
```
