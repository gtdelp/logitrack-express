import { useSyncExternalStore } from 'react';

import {
  isValidTrackingCode,
  type PackageStatus,
  type WarehousePackage,
} from '../models/package.model';

/**
 * Datos simulados (Tarea 1). Cubren las 9 combinaciones prioridad × estado.
 * `Object.freeze` convierte el estado inicial en inmutable también en ejecución.
 */
const MOCK_PACKAGES: readonly WarehousePackage[] = Object.freeze([
  {
    id: '3f2b8c1e-6a4d-4f9b-9c2a-1d7e5b8a0c11',
    trackingCode: 'LTK-A1B2-ES',
    destinationHub: 'Madrid · Coslada',
    weightKg: 12.4,
    priority: 'CRITICAL',
    status: 'IN_TRANSIT',
    timestamp: new Date('2026-11-24T07:15:00Z'),
  },
  {
    id: '8d4e2a7f-1c3b-4e6d-a5f8-2b9c7d1e3f22',
    trackingCode: 'LTK-C3D4-ES',
    destinationHub: 'Barcelona · Zona Franca',
    weightKg: 3.8,
    priority: 'CRITICAL',
    status: 'INSPECTED',
    timestamp: new Date('2026-11-24T07:42:00Z'),
  },
  {
    id: 'b6a1f9d3-7e2c-4a8b-8d5f-3c1e9a7b5d33',
    trackingCode: 'LTK-E5F6-ES',
    destinationHub: 'Valencia · Puerto',
    weightKg: 27.0,
    priority: 'CRITICAL',
    status: 'REJECTED',
    timestamp: new Date('2026-11-24T08:05:00Z'),
  },
  {
    id: 'c9e3b5a7-2d4f-4c1e-b7a9-4d2f1b8c6e44',
    trackingCode: 'LTK-G7H8-ES',
    destinationHub: 'Sevilla · Majarabique',
    weightKg: 1.2,
    priority: 'STANDARD',
    status: 'IN_TRANSIT',
    timestamp: new Date('2026-11-24T08:31:00Z'),
  },
  {
    id: 'd1f7c3e9-5b2a-4d6f-9e1b-5e3a2c9d7f55',
    trackingCode: 'LTK-J9K0-ES',
    destinationHub: 'Zaragoza · Plaza',
    weightKg: 8.6,
    priority: 'STANDARD',
    status: 'INSPECTED',
    timestamp: new Date('2026-11-24T09:02:00Z'),
  },
  {
    id: 'e4a2d8f6-9c1e-4b3a-8f2d-6f4b3d1e8a66',
    trackingCode: 'LTK-L1M2-ES',
    destinationHub: 'Bilbao · Arasur',
    weightKg: 15.9,
    priority: 'STANDARD',
    status: 'REJECTED',
    timestamp: new Date('2026-11-24T09:27:00Z'),
  },
  {
    id: 'f5b3e1a9-3d7c-4e2f-a1c4-7a5c4e2f9b77',
    trackingCode: 'LTK-N3P4-ES',
    destinationHub: 'Málaga · Guadalhorce',
    weightKg: 0.9,
    priority: 'LOW',
    status: 'IN_TRANSIT',
    timestamp: new Date('2026-11-24T10:11:00Z'),
  },
  {
    id: 'a7c5f3b1-4e9d-4a6c-b2e8-8b6d5f3a1c88',
    trackingCode: 'LTK-Q5R6-ES',
    destinationHub: 'Valladolid · Centrolid',
    weightKg: 5.3,
    priority: 'LOW',
    status: 'INSPECTED',
    timestamp: new Date('2026-11-24T10:48:00Z'),
  },
  {
    id: '1b9d7a5c-6f3e-4c8a-9d1f-9c7e6a4b2d99',
    trackingCode: 'LTK-S7T8-ES',
    destinationHub: 'A Coruña · Arteixo',
    weightKg: 21.7,
    priority: 'LOW',
    status: 'REJECTED',
    timestamp: new Date('2026-11-24T11:20:00Z'),
  },
] satisfies WarehousePackage[]);

type Listener = () => void;

/**
 * Servicio de datos (capa de estado). Equivale al PackageService del enunciado:
 * guarda el estado de forma privada, nunca lo muta y avisa a quien esté suscrito.
 * React lo consume con `useSyncExternalStore`, el mecanismo oficial para
 * almacenes externos, así que la vista no duplica el estado.
 */
export class PackageService {
  #packages: readonly WarehousePackage[];
  readonly #listeners = new Set<Listener>();

  constructor(initial: readonly WarehousePackage[] = MOCK_PACKAGES) {
    const invalid = initial.find((p) => !isValidTrackingCode(p.trackingCode));
    if (invalid) {
      throw new Error(`Código de seguimiento no válido: ${invalid.trackingCode}`);
    }
    this.#packages = initial;
  }

  /** Instantánea inmutable: la referencia sólo cambia cuando cambia el estado. */
  getSnapshot = (): readonly WarehousePackage[] => this.#packages;

  subscribe = (listener: Listener): (() => void) => {
    this.#listeners.add(listener);
    return () => this.#listeners.delete(listener);
  };

  /**
   * Cambia el estado de un paquete creando un array y un objeto nuevos.
   * Devuelve `false` si el id no existe o el estado ya era ese.
   */
  updateStatus(id: string, next: PackageStatus): boolean {
    const current = this.#packages.find((p) => p.id === id);
    if (!current || current.status === next) {
      return false;
    }
    this.#packages = Object.freeze(
      this.#packages.map((p) => (p.id === id ? { ...p, status: next, timestamp: new Date() } : p)),
    );
    this.#listeners.forEach((notify) => notify());
    return true;
  }
}

/** Instancia única de la aplicación (equivalente a `providedIn: 'root'`). */
export const packageService = new PackageService();

/** Hook de lectura: re-renderiza el componente sólo cuando cambia el estado. */
export function usePackages(service: PackageService = packageService): readonly WarehousePackage[] {
  return useSyncExternalStore(service.subscribe, service.getSnapshot);
}
