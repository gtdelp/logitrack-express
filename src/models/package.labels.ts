import type { PackagePriority, PackageStatus } from './package.model';

/** Textos visibles: el estado nunca se comunica sólo con color (WCAG 1.4.1). */
export const PRIORITY_LABEL: Readonly<Record<PackagePriority, string>> = {
  CRITICAL: 'Crítica',
  STANDARD: 'Estándar',
  LOW: 'Baja',
};

export const STATUS_LABEL: Readonly<Record<PackageStatus, string>> = {
  IN_TRANSIT: 'En tránsito',
  INSPECTED: 'Inspeccionado',
  REJECTED: 'Rechazado',
};
