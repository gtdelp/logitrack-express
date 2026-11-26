/**
 * Modelo de dominio de LogiTrack Express (Tarea 1).
 *
 * Las uniones literales impiden en compilación valores fuera de catálogo:
 * con `strict: true`, asignar `'URGENT'` a `priority` es un error de tipos.
 */

export const PRIORITIES = ['CRITICAL', 'STANDARD', 'LOW'] as const;
export const STATUSES = ['IN_TRANSIT', 'INSPECTED', 'REJECTED'] as const;

export type PackagePriority = (typeof PRIORITIES)[number];
export type PackageStatus = (typeof STATUSES)[number];

export interface WarehousePackage {
  /** UUID v4 del bulto. */
  readonly id: string;
  /** Código de seguimiento con formato LTK-XXXX-ES. */
  readonly trackingCode: string;
  readonly destinationHub: string;
  readonly weightKg: number;
  readonly priority: PackagePriority;
  readonly status: PackageStatus;
  readonly timestamp: Date;
}

/** Evento que el componente hijo emite al padre (Tarea 3). */
export interface StatusChangeEvent {
  readonly id: string;
  readonly newStatus: PackageStatus;
}

/** LTK + 4 caracteres alfanuméricos en mayúscula + ES. */
export const TRACKING_CODE_PATTERN = /^LTK-[A-Z0-9]{4}-ES$/;

export function isValidTrackingCode(code: string): boolean {
  return TRACKING_CODE_PATTERN.test(code);
}
