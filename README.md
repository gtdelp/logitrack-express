# LogiTrack Express

[![CI/CD](https://github.com/gtdelp/logitrack-express/actions/workflows/ci.yml/badge.svg)](https://github.com/gtdelp/logitrack-express/actions/workflows/ci.yml)

Interfaz móvil/tablet para que los operarios de almacén reciban, inspeccionen y clasifiquen paquetes en cinta transportadora.
Actividad 2 de **Desarrollo de Interfaces (0488)** · 2º DAM · curso 2026/2027.

**Stack:** Ionic 9 · React 19 · TypeScript 5.9 (`strict`) · Vite 8 · Vitest · Docker · LocalStack · GitHub Actions · Vercel.

| Móvil | Filtro | Antes / después |
|:-:|:-:|:-:|
| ![Lista](evidence/capturas/t2-movil-lista.png) | ![Filtro](evidence/capturas/t2-movil-filtro-critica.png) | ![Después](evidence/capturas/t3-despues.png) |

## Arquitectura

```
src/
├── models/      package.model.ts      WarehousePackage, uniones literales, formato LTK-XXXX-ES
├── services/    package.service.ts    estado privado inmutable + useSyncExternalStore
├── hooks/       usePackageFilter.ts   filtrado con useDeferredValue + useMemo (Tarea 5)
├── components/  PackageCard.tsx       componente presentacional: props + onStatusChange
└── pages/       Home.tsx              contenedor: cabecera, filtro, búsqueda, IonItemSliding
```

Flujo: `PackageCard` emite `{ id, newStatus }` → `Home` llama a `packageService.updateStatus` → el servicio crea un estado nuevo y avisa → React re-renderiza.

## Puesta en marcha

```bash
npm ci
ionic serve                     # http://localhost:8100
npx tsc --noEmit && npx vitest run && npm run build
```

### Despliegue local: Docker + AWS emulado (LocalStack)

```bash
docker compose up --build -d
# App en nginx:      http://localhost:8080
# Sitio en S3 local: http://logitrack-express.s3-website.localhost.localstack.cloud:4566/
```

`s3-deploy` crea el bucket, activa el alojamiento web estático y sincroniza el build. Usa credenciales ficticias (`test/test`).

### CI/CD

`.github/workflows/ci.yml`: tipos + tests + build → Lighthouse (falla si accesibilidad < 100) → imagen Docker con smoke test → despliegue en LocalStack S3.
Producción en Vercel: **https://logitrack-express-sooty.vercel.app** (Lighthouse móvil: 90 · 100 · 100 · 100). Configuración en `vercel.json`.

## Accesibilidad

Lighthouse (móvil): **84 → 100** en accesibilidad. Detalle de los criterios WCAG 2.1 AA corregidos en [`evidence/tarea4/wcag-table.md`](evidence/tarea4/wcag-table.md).

## Evidencias

Todo lo que se cita en la memoria está en [`evidence/`](evidence/). Las capturas se regeneran con:

```bash
node scripts/evidencias/capturas.mjs
node scripts/evidencias/captura-devtools.mjs http://localhost:8110/home evidence/capturas/t2-devtools-consola.png console
```

Datos 100 % sintéticos.
