import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, test, vi } from 'vitest';

import type { WarehousePackage } from '../models/package.model';
import PackageCard from './PackageCard';

const pkg: WarehousePackage = {
  id: 'pkg-1',
  trackingCode: 'LTK-T3ST-ES',
  destinationHub: 'Madrid · Coslada',
  weightKg: 4.5,
  priority: 'CRITICAL',
  status: 'IN_TRANSIT',
  timestamp: new Date('2026-11-26T08:00:00Z'),
};

describe('PackageCard (Tarea 3)', () => {
  test('pinta los datos recibidos por props con texto, no sólo color', () => {
    render(<PackageCard pkg={pkg} onStatusChange={() => undefined} />);
    expect(screen.getByText('LTK-T3ST-ES')).toBeDefined();
    expect(screen.getByText('Crítica')).toBeDefined();
    expect(screen.getByText('En tránsito')).toBeDefined();
  });

  test('emite { id, newStatus } al padre al pulsar cada acción', () => {
    const onStatusChange = vi.fn();
    render(<PackageCard pkg={pkg} onStatusChange={onStatusChange} />);

    fireEvent.click(screen.getByLabelText('Marcar LTK-T3ST-ES como inspeccionado'));
    fireEvent.click(screen.getByLabelText('Marcar LTK-T3ST-ES como rechazado'));

    expect(onStatusChange).toHaveBeenNthCalledWith(1, { id: 'pkg-1', newStatus: 'INSPECTED' });
    expect(onStatusChange).toHaveBeenNthCalledWith(2, { id: 'pkg-1', newStatus: 'REJECTED' });
  });

  test('desactiva la acción que coincide con el estado actual', () => {
    render(<PackageCard pkg={{ ...pkg, status: 'INSPECTED' }} onStatusChange={() => undefined} />);
    const inspect = screen.getByLabelText('Marcar LTK-T3ST-ES como inspeccionado');
    const reject = screen.getByLabelText('Marcar LTK-T3ST-ES como rechazado');
    expect(Reflect.get(inspect, 'disabled')).toBe(true);
    expect(Reflect.get(reject, 'disabled')).toBe(false);
  });

  test('es presentacional: no importa el servicio de datos', async () => {
    const source = await import('./PackageCard.tsx?raw');
    expect(source.default).not.toMatch(/package\.service/);
  });
});
