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
        <IonButton
          fill="clear"
          color="success"
          disabled={pkg.status === 'INSPECTED'}
          onClick={() => emit('INSPECTED')}
        >
          <IonIcon slot="icon-only" icon={checkmarkCircleOutline} />
        </IonButton>
        <IonButton
          fill="clear"
          color="danger"
          disabled={pkg.status === 'REJECTED'}
          onClick={() => emit('REJECTED')}
        >
          <IonIcon slot="icon-only" icon={closeCircleOutline} />
        </IonButton>
      </div>
    </div>
  );
}
