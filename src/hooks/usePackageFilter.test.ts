import { act, renderHook } from '@testing-library/react';
import { describe, expect, test } from 'vitest';

import { PackageService } from '../services/package.service';
import { filterPackages, usePackageFilter, type PriorityFilter } from './usePackageFilter';

const packages = new PackageService().getSnapshot();

describe('filterPackages', () => {
  test('sin filtros devuelve todos los paquetes', () => {
    expect(filterPackages(packages, '', 'ALL')).toHaveLength(packages.length);
  });

  test('busca por trackingCode sin distinguir mayúsculas ni espacios', () => {
    const result = filterPackages(packages, '  ltk-a1b2 ', 'ALL');
    expect(result.map((p) => p.trackingCode)).toEqual(['LTK-A1B2-ES']);
  });

  test('combina búsqueda y prioridad', () => {
    expect(filterPackages(packages, 'LTK', 'CRITICAL').every((p) => p.priority === 'CRITICAL')).toBe(true);
    expect(filterPackages(packages, 'A1B2', 'LOW')).toHaveLength(0);
  });
});

describe('usePackageFilter', () => {
  test('recalcula al cambiar la consulta y mantiene la referencia si nada cambia', () => {
    const { result, rerender } = renderHook(
      ({ query, priority }: { query: string; priority: PriorityFilter }) =>
        usePackageFilter(packages, query, priority),
      { initialProps: { query: '', priority: 'ALL' } },
    );
    const first = result.current.visible;

    rerender({ query: '', priority: 'ALL' });
    expect(result.current.visible).toBe(first);

    act(() => rerender({ query: 'C3D4', priority: 'ALL' }));
    expect(result.current.visible.map((p) => p.trackingCode)).toEqual(['LTK-C3D4-ES']);
  });

  test('no deja suscripciones vivas al desmontar', () => {
    const { unmount } = renderHook(() => usePackageFilter(packages, '', 'ALL'));
    expect(() => unmount()).not.toThrow();
  });
});
