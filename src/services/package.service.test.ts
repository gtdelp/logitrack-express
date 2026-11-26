import { describe, expect, test, vi } from 'vitest';

import { isValidTrackingCode, PRIORITIES, STATUSES } from '../models/package.model';
import { PackageService } from './package.service';

describe('PackageService', () => {
  test('los datos simulados cubren todas las combinaciones prioridad × estado', () => {
    const packages = new PackageService().getSnapshot();
    for (const priority of PRIORITIES) {
      for (const status of STATUSES) {
        expect(packages.some((p) => p.priority === priority && p.status === status)).toBe(true);
      }
    }
  });

  test('todos los códigos siguen el formato LTK-XXXX-ES', () => {
    const packages = new PackageService().getSnapshot();
    expect(packages.every((p) => isValidTrackingCode(p.trackingCode))).toBe(true);
  });

  test('updateStatus crea un estado nuevo sin mutar el anterior', () => {
    const service = new PackageService();
    const before = service.getSnapshot();
    const target = before.find((p) => p.status === 'IN_TRANSIT');
    expect(target).toBeDefined();
    if (!target) return;

    expect(service.updateStatus(target.id, 'INSPECTED')).toBe(true);

    const after = service.getSnapshot();
    expect(after).not.toBe(before);
    expect(before.find((p) => p.id === target.id)?.status).toBe('IN_TRANSIT');
    expect(after.find((p) => p.id === target.id)?.status).toBe('INSPECTED');
    expect(Object.isFrozen(after)).toBe(true);
  });

  test('notifica a los suscriptores y deja de hacerlo al cancelar', () => {
    const service = new PackageService();
    const listener = vi.fn();
    const unsubscribe = service.subscribe(listener);
    const id = service.getSnapshot()[0]?.id ?? '';

    service.updateStatus(id, 'REJECTED');
    expect(listener).toHaveBeenCalledTimes(1);

    unsubscribe();
    service.updateStatus(id, 'INSPECTED');
    expect(listener).toHaveBeenCalledTimes(1);
  });

  test('devuelve false si el id no existe o el estado no cambia', () => {
    const service = new PackageService();
    const first = service.getSnapshot()[0];
    expect(service.updateStatus('no-existe', 'INSPECTED')).toBe(false);
    expect(first && service.updateStatus(first.id, first.status)).toBe(false);
  });

  test('rechaza datos con códigos mal formados', () => {
    expect(
      () =>
        new PackageService([
          {
            id: 'x',
            trackingCode: 'BAD-CODE',
            destinationHub: 'Madrid',
            weightKg: 1,
            priority: 'LOW',
            status: 'IN_TRANSIT',
            timestamp: new Date(),
          },
        ]),
    ).toThrow();
  });
});
