import {
  IonContent,
  IonHeader,
  IonIcon,
  IonItem,
  IonItemOption,
  IonItemOptions,
  IonItemSliding,
  IonList,
  IonPage,
  IonSearchbar,
  IonSelect,
  IonSelectOption,
  IonTitle,
  IonToolbar,
} from '@ionic/react';
import { checkmarkCircleOutline, closeCircleOutline } from 'ionicons/icons';
import { useCallback, useState } from 'react';

import PackageCard from '../components/PackageCard';
import { isPriorityFilter, usePackageFilter, type PriorityFilter } from '../hooks/usePackageFilter';
import { PRIORITY_LABEL } from '../models/package.labels';
import { PRIORITIES, type StatusChangeEvent } from '../models/package.model';
import { packageService, usePackages } from '../services/package.service';
import './Home.css';




const Home: React.FC = () => {
  const packages = usePackages();
  const [priority, setPriority] = useState<PriorityFilter>('ALL');
  const [query, setQuery] = useState('');

  // Tarea 5: filtrado reactivo sin suscripciones manuales (ver hooks/usePackageFilter.ts).
  const { visible, isStale } = usePackageFilter(packages, query, priority);

  // El padre es el único que habla con el servicio: el hijo sólo emite.
  const handleStatusChange = useCallback(({ id, newStatus }: StatusChangeEvent) => {
    packageService.updateStatus(id, newStatus);
  }, []);

  return (
    <IonPage>
      <IonHeader>
        <IonToolbar>
          <IonTitle>LogiTrack Express</IonTitle>
          <IonSelect
            slot="end"
            className="priority-select"
            label="Prioridad"
            labelPlacement="stacked"
            interface="popover"
            value={priority}
            onIonChange={(e) => {
              const value: unknown = e.detail.value;
              if (isPriorityFilter(value)) setPriority(value);
            }}
          >
            <IonSelectOption value="ALL">Todas</IonSelectOption>
            {PRIORITIES.map((p) => (
              <IonSelectOption key={p} value={p}>
                {PRIORITY_LABEL[p]}
              </IonSelectOption>
            ))}
          </IonSelect>
        </IonToolbar>
        <IonToolbar>
          <IonSearchbar
            placeholder="Buscar por código LTK-XXXX-ES"
            value={query}
            onIonInput={(e) => setQuery(e.detail.value ?? '')}
          />
        </IonToolbar>
      </IonHeader>

      <IonContent fullscreen>
        {/* Región viva: el lector de pantalla anuncia el resultado del filtro (WCAG 4.1.3). */}
        <p className="visually-hidden" role="status" aria-live="polite">
          {visible.length === 1 ? '1 paquete visible' : `${visible.length} paquetes visibles`}
        </p>
        {visible.length > 0 ? (
          <IonList className={isStale ? 'list--stale' : undefined} aria-busy={isStale}>
            {visible.map((pkg) => (
              <IonItemSliding key={pkg.id}>
                <IonItem lines="full">
                  <PackageCard pkg={pkg} onStatusChange={handleStatusChange} />
                </IonItem>
                <IonItemOptions side="end">
                  <IonItemOption
                    color="success"
                    aria-label={`Marcar ${pkg.trackingCode} como inspeccionado`}
                    disabled={pkg.status === 'INSPECTED'}
                    onClick={() => handleStatusChange({ id: pkg.id, newStatus: 'INSPECTED' })}
                  >
                    <IonIcon slot="icon-only" icon={checkmarkCircleOutline} aria-hidden="true" />
                  </IonItemOption>
                  <IonItemOption
                    color="danger"
                    aria-label={`Marcar ${pkg.trackingCode} como rechazado`}
                    disabled={pkg.status === 'REJECTED'}
                    onClick={() => handleStatusChange({ id: pkg.id, newStatus: 'REJECTED' })}
                  >
                    <IonIcon slot="icon-only" icon={closeCircleOutline} aria-hidden="true" />
                  </IonItemOption>
                </IonItemOptions>
              </IonItemSliding>
            ))}
          </IonList>
        ) : (
          <div className="empty-state">
            <p>No hay paquetes que coincidan con la búsqueda.</p>
            <p>Revisa el código o cambia el filtro de prioridad.</p>
          </div>
        )}
      </IonContent>
    </IonPage>
  );
};

export default Home;
