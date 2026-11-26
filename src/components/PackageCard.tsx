import { IonBadge, IonButton, IonIcon, IonLabel } from '@ionic/react';
import { checkmarkCircleOutline, closeCircleOutline } from 'ionicons/icons';

import type { StatusChangeEvent, WarehousePackage } from '../models/package.model';
import { PRIORITY_LABEL, STATUS_LABEL } from '../models/package.labels';
import './PackageCard.css';

export interface PackageCardProps {
  /** Equivale al `input.required<WarehousePackage>()` de Angular. */
  readonly pkg: WarehousePackage;
  /** Equivale al `output<{ id, newStatus }>()`: el hijo sólo emite, no conoce el servicio. */
  readonly onStatusChange: (event: StatusChangeEvent) => void;
}

const timeFormatter = new Intl.DateTimeFormat('es-ES', { hour: '2-digit', minute: '2-digit' });

/**
 * Componente presentacional reutilizable (Tarea 3).
 * No importa el servicio ni guarda estado propio: recibe el paquete por props
 * y comunica la intención del operario al padre mediante `onStatusChange`.
 */
export default function PackageCard({ pkg, onStatusChange }: PackageCardProps) {
  const emit = (newStatus: StatusChangeEvent['newStatus']) => onStatusChange({ id: pkg.id, newStatus });

  return (
    <div className={`package-card package-card--${pkg.status.toLowerCase()}`} data-testid="package-card">
      <IonLabel className="package-card__body">
        <h2 className="package-card__code">{pkg.trackingCode}</h2>
        <p className="package-card__meta">
          {pkg.destinationHub} · {pkg.weightKg.toLocaleString('es-ES')} kg · {timeFormatter.format(pkg.timestamp)}
        </p>
        <div className="package-card__badges">
          <IonBadge className={`badge badge--priority-${pkg.priority.toLowerCase()}`}>
            {PRIORITY_LABEL[pkg.priority]}
          </IonBadge>
          <IonBadge className={`badge badge--status-${pkg.status.toLowerCase()}`}>{STATUS_LABEL[pkg.status]}</IonBadge>
        </div>
      </IonLabel>

      <div className="package-card__actions">
        {/* Botones de solo icono: nombre accesible explícito (WCAG 4.1.2) e icono oculto al lector. */}
        <IonButton
          fill="clear"
          color="success"
          aria-label={`Marcar ${pkg.trackingCode} como inspeccionado`}
          disabled={pkg.status === 'INSPECTED'}
          onClick={() => emit('INSPECTED')}
        >
          <IonIcon slot="icon-only" icon={checkmarkCircleOutline} aria-hidden="true" />
        </IonButton>
        <IonButton
          fill="clear"
          color="danger"
          aria-label={`Marcar ${pkg.trackingCode} como rechazado`}
          disabled={pkg.status === 'REJECTED'}
          onClick={() => emit('REJECTED')}
        >
          <IonIcon slot="icon-only" icon={closeCircleOutline} aria-hidden="true" />
        </IonButton>
      </div>
    </div>
  );
}
