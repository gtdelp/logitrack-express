/**
 * Tarea 5 · Banco de pruebas de la auditoría.
 *
 * Reproduce el patrón de la respuesta sellada de la IA (evidence/tarea5/respuesta-ia-rxjs.md)
 * para MEDIR, no suponer, su comportamiento de memoria y de concurrencia.
 * `rxjs` es sólo dependencia de desarrollo: la app final no la usa.
 */
import { act, renderHook } from '@testing-library/react';
import { useEffect, useRef, useState } from 'react';
import { BehaviorSubject, debounceTime, distinctUntilChanged, map, startWith, Subject, switchMap } from 'rxjs';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';

import { usePackageFilter } from '../hooks/usePackageFilter';
import type { WarehousePackage } from '../models/package.model';
import { PackageService } from '../services/package.service';

const initial = new PackageService().getSnapshot();

/** Servicio con BehaviorSubject, como propone la IA. */
function createAiService() {
  const packages$ = new BehaviorSubject<readonly WarehousePackage[]>(initial);
  return {
    packages$,
    searchByTrackingCode: (term: string) =>
      packages$.pipe(map((list) => (term === '' ? list : list.filter((p) => p.trackingCode.includes(term))))),
  };
}

/** Hook con el patrón literal de la IA; `withCleanup=false` simula olvidar el unsubscribe. */
function useAiSearch(service: ReturnType<typeof createAiService>, withCleanup: boolean) {
  const [results, setResults] = useState<readonly WarehousePackage[]>(initial);
  const search$ = useRef(new Subject<string>()).current;
  useEffect(() => {
    const sub = search$
      .pipe(
        debounceTime(300),
        map((t) => t.trim().toUpperCase()),
        startWith(''),
        distinctUntilChanged(),
        switchMap((t) => service.searchByTrackingCode(t)),
      )
      .subscribe(setResults);
    return withCleanup ? () => sub.unsubscribe() : undefined;
  }, [search$, service, withCleanup]);
  return { results, search$ };
}

describe('Tarea 5 · auditoría medida de la respuesta de la IA', () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  test('con la limpieza de la IA, al desmontar no queda ninguna suscripción viva', () => {
    const service = createAiService();
    const { unmount } = renderHook(() => useAiSearch(service, true));
    expect(service.packages$.observed).toBe(true);
    unmount();
    expect(service.packages$.observed).toBe(false);
  });

  test('sin la limpieza (error típico), la suscripción sobrevive al componente: fuga de memoria', () => {
    const service = createAiService();
    const { unmount } = renderHook(() => useAiSearch(service, false));
    unmount();
    expect(service.packages$.observed).toBe(true);
  });

  test('desfase de concurrencia: durante 300 ms la lista no corresponde al texto escrito', () => {
    const service = createAiService();
    const { result } = renderHook(() => useAiSearch(service, true));
    act(() => result.current.search$.next('C3D4'));
    expect(result.current.results).toHaveLength(9); // el usuario ya ve «C3D4» en el buscador
    act(() => vi.advanceTimersByTime(300));
    expect(result.current.results.map((p) => p.trackingCode)).toEqual(['LTK-C3D4-ES']);
  });

  test('versión final: resultado coherente sin temporizadores ni suscripciones', () => {
    const { result, unmount } = renderHook(() => usePackageFilter(initial, 'C3D4', 'ALL'));
    expect(result.current.visible.map((p) => p.trackingCode)).toEqual(['LTK-C3D4-ES']);
    expect(() => unmount()).not.toThrow();
  });

  test('la app final no importa rxjs en ningún módulo de producción', () => {
    const modules = import.meta.glob(['../**/*.{ts,tsx}', '!../**/*.test.{ts,tsx}'], {
      query: '?raw',
      import: 'default',
      eager: true,
    });
    const offenders = Object.entries(modules).filter(([, src]) => /from 'rxjs'/.test(String(src)));
    expect(offenders.map(([file]) => file)).toEqual([]);
  });
});

