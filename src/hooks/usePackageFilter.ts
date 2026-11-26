import { useDeferredValue, useMemo } from 'react';

import type { PackagePriority, WarehousePackage } from '../models/package.model';

export type PriorityFilter = PackagePriority | 'ALL';

/** Normaliza la búsqueda una sola vez: sin espacios y en mayúsculas. */
export function normalizeQuery(query: string): string {
  return query.trim().toUpperCase();
}

/** Función pura: fácil de testear y sin efectos secundarios. */
export function filterPackages(
  packages: readonly WarehousePackage[],
  query: string,
  priority: PriorityFilter,
): readonly WarehousePackage[] {
  const term = normalizeQuery(query);
  return packages.filter(
    (p) => (priority === 'ALL' || p.priority === priority) && (term === '' || p.trackingCode.includes(term)),
  );
}

/**
 * Filtrado reactivo final (Tarea 5), equivalente React a `signal()` + `computed()`.
 *
 * - `useDeferredValue` sustituye a `debounceTime`: el campo de texto se pinta al
 *   instante y la lista se recalcula con prioridad baja, sin un retraso fijo de 300 ms.
 * - `useMemo` sustituye a `distinctUntilChanged` + `switchMap`: sólo recalcula si cambia
 *   alguna dependencia y, al ser un cálculo síncrono, no hay peticiones que cancelar.
 * - No crea `Subject`, `Observable` ni suscripciones: no hay nada que limpiar al
 *   desmontar, así que no puede haber fugas de memoria.
 * - Lee el estado de una única fuente (`usePackages`), sin copiarlo a otro `useState`.
 */
export function usePackageFilter(
  packages: readonly WarehousePackage[],
  query: string,
  priority: PriorityFilter,
): { readonly visible: readonly WarehousePackage[]; readonly isStale: boolean } {
  const deferredQuery = useDeferredValue(query);
  const visible = useMemo(
    () => filterPackages(packages, deferredQuery, priority),
    [packages, deferredQuery, priority],
  );
  return { visible, isStale: deferredQuery !== query };
}

/** Type guard: valida el valor que llega del IonSelect sin usar casts. */
export function isPriorityFilter(value: unknown): value is PriorityFilter {
  return value === 'ALL' || value === 'CRITICAL' || value === 'STANDARD' || value === 'LOW';
}
