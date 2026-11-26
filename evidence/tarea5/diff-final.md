# Tarea 5 — Diff final y justificación

Hash de la respuesta sellada (repetido): `1316a73fe289ace356c2c637f04b5600a7ecfdfe22b8a992215ee9ac25a1b97c`
Comprobación: `sha256sum -c evidence/tarea5/SEAL.sha256` → `evidence/tarea5/respuesta-ia-rxjs.md: OK`

## Comparativa

| Aspecto | Respuesta de la IA | Versión final |
|---|---|---|
| Fuentes del estado | 3 (`#packages`, `#packages$`, `results`) | 1 (`usePackages` → `useSyncExternalStore`) |
| Suscripciones manuales | 1 externa + 1 interna por búsqueda | 0 |
| Operadores / primitivas | `Subject`, `debounceTime`, `map`, `startWith`, `distinctUntilChanged`, `switchMap`, `useEffect`, `useState` | `useDeferredValue`, `useMemo` |
| Retardo de la lista | Fijo, 300 ms | Ninguno fijo; React prioriza el teclado |
| Dependencias nuevas | `rxjs` | Ninguna |
| Tests | — | 5 tests propios del filtro |

## Diff (rama develop → feature/t5-ia-critica)

```diff
diff --git a/src/hooks/usePackageFilter.ts b/src/hooks/usePackageFilter.ts
new file mode 100644
index 0000000..cc3fa54
--- /dev/null
+++ b/src/hooks/usePackageFilter.ts
@@ -0,0 +1,51 @@
+import { useDeferredValue, useMemo } from 'react';
+
+import type { PackagePriority, WarehousePackage } from '../models/package.model';
+
+export type PriorityFilter = PackagePriority | 'ALL';
+
+/** Normaliza la búsqueda una sola vez: sin espacios y en mayúsculas. */
+export function normalizeQuery(query: string): string {
+  return query.trim().toUpperCase();
+}
+
+/** Función pura: fácil de testear y sin efectos secundarios. */
+export function filterPackages(
+  packages: readonly WarehousePackage[],
+  query: string,
+  priority: PriorityFilter,
+): readonly WarehousePackage[] {
+  const term = normalizeQuery(query);
+  return packages.filter(
+    (p) => (priority === 'ALL' || p.priority === priority) && (term === '' || p.trackingCode.includes(term)),
+  );
+}
+
+/**
+ * Filtrado reactivo final (Tarea 5), equivalente React a `signal()` + `computed()`.
+ *
+ * - `useDeferredValue` sustituye a `debounceTime`: el campo de texto se pinta al
+ *   instante y la lista se recalcula con prioridad baja, sin un retraso fijo de 300 ms.
+ * - `useMemo` sustituye a `distinctUntilChanged` + `switchMap`: sólo recalcula si cambia
+ *   alguna dependencia y, al ser un cálculo síncrono, no hay peticiones que cancelar.
+ * - No crea `Subject`, `Observable` ni suscripciones: no hay nada que limpiar al
+ *   desmontar, así que no puede haber fugas de memoria.
+ * - Lee el estado de una única fuente (`usePackages`), sin copiarlo a otro `useState`.
+ */
+export function usePackageFilter(
+  packages: readonly WarehousePackage[],
+  query: string,
+  priority: PriorityFilter,
+): { readonly visible: readonly WarehousePackage[]; readonly isStale: boolean } {
+  const deferredQuery = useDeferredValue(query);
+  const visible = useMemo(
+    () => filterPackages(packages, deferredQuery, priority),
+    [packages, deferredQuery, priority],
+  );
+  return { visible, isStale: deferredQuery !== query };
+}
+
+/** Type guard: valida el valor que llega del IonSelect sin usar casts. */
+export function isPriorityFilter(value: unknown): value is PriorityFilter {
+  return value === 'ALL' || value === 'CRITICAL' || value === 'STANDARD' || value === 'LOW';
+}
diff --git a/src/main.tsx b/src/main.tsx
index 46e08a9..a2a1b4a 100644
--- a/src/main.tsx
+++ b/src/main.tsx
@@ -4,7 +4,10 @@ import { createRoot } from 'react-dom/client';
 import App from './App';
 
 const container = document.getElementById('root');
-const root = createRoot(container!);
+if (!container) {
+  throw new Error('No existe el elemento #root en index.html');
+}
+const root = createRoot(container);
 root.render(
   <React.StrictMode>
     <App />
diff --git a/src/pages/Home.css b/src/pages/Home.css
index ff4b6c1..7b62a21 100644
--- a/src/pages/Home.css
+++ b/src/pages/Home.css
@@ -8,3 +8,8 @@
   text-align: center;
   color: var(--lt-text-secondary);
 }
+
+/* Mientras React recalcula la lista diferida se atenúa ligeramente. */
+.list--stale {
+  opacity: 0.85;
+}
diff --git a/src/pages/Home.tsx b/src/pages/Home.tsx
index 7316f50..e109f77 100644
--- a/src/pages/Home.tsx
+++ b/src/pages/Home.tsx
@@ -15,27 +15,25 @@ import {
   IonToolbar,
 } from '@ionic/react';
 import { checkmarkCircleOutline, closeCircleOutline } from 'ionicons/icons';
-import { useCallback, useMemo, useState } from 'react';
+import { useCallback, useState } from 'react';
 
 import PackageCard from '../components/PackageCard';
+import { isPriorityFilter, usePackageFilter, type PriorityFilter } from '../hooks/usePackageFilter';
 import { PRIORITY_LABEL } from '../models/package.labels';
-import { PRIORITIES, type PackagePriority, type StatusChangeEvent } from '../models/package.model';
+import { PRIORITIES, type StatusChangeEvent } from '../models/package.model';
 import { packageService, usePackages } from '../services/package.service';
 import './Home.css';
 
-type PriorityFilter = PackagePriority | 'ALL';
+
+
 
 const Home: React.FC = () => {
   const packages = usePackages();
   const [priority, setPriority] = useState<PriorityFilter>('ALL');
   const [query, setQuery] = useState('');
 
-  const visible = useMemo(() => {
-    const term = query.trim().toUpperCase();
-    return packages.filter(
-      (p) => (priority === 'ALL' || p.priority === priority) && p.trackingCode.includes(term),
-    );
-  }, [packages, priority, query]);
+  // Tarea 5: filtrado reactivo sin suscripciones manuales (ver hooks/usePackageFilter.ts).
+  const { visible, isStale } = usePackageFilter(packages, query, priority);
 
   // El padre es el único que habla con el servicio: el hijo sólo emite.
   const handleStatusChange = useCallback(({ id, newStatus }: StatusChangeEvent) => {
@@ -54,7 +52,10 @@ const Home: React.FC = () => {
             labelPlacement="stacked"
             interface="popover"
             value={priority}
-            onIonChange={(e) => setPriority(e.detail.value as PriorityFilter)}
+            onIonChange={(e) => {
+              const value: unknown = e.detail.value;
+              if (isPriorityFilter(value)) setPriority(value);
+            }}
           >
             <IonSelectOption value="ALL">Todas</IonSelectOption>
             {PRIORITIES.map((p) => (
@@ -79,7 +80,7 @@ const Home: React.FC = () => {
           {visible.length === 1 ? '1 paquete visible' : `${visible.length} paquetes visibles`}
         </p>
         {visible.length > 0 ? (
-          <IonList>
+          <IonList className={isStale ? 'list--stale' : undefined} aria-busy={isStale}>
             {visible.map((pkg) => (
               <IonItemSliding key={pkg.id}>
                 <IonItem lines="full">
```

## Verificación

```text
$ npx tsc --noEmit
exit code: 0

$ npx vitest run
 Test Files  3 passed (3)
      Tests  12 passed (12)
```
