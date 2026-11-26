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
import { useCallback, useMemo, useState } from 'react';

import PackageCard from '../components/PackageCard';
import { PRIORITY_LABEL } from '../models/package.labels';
import { PRIORITIES, type PackagePriority, type StatusChangeEvent } from '../models/package.model';
import { packageService, usePackages } from '../services/package.service';
import './Home.css';

type PriorityFilter = PackagePriority | 'ALL';

const Home: React.FC = () => {
  const packages = usePackages();
  const [priority, setPriority] = useState<PriorityFilter>('ALL');
  const [query, setQuery] = useState('');

  const visible = useMemo(() => {
    const term = query.trim().toUpperCase();
    return packages.filter(
      (p) => (priority === 'ALL' || p.priority === priority) && p.trackingCode.includes(term),
    );
  }, [packages, priority, query]);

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
            onIonChange={(e) => setPriority(e.detail.value as PriorityFilter)}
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
        {visible.length > 0 ? (
          <IonList>
            {visible.map((pkg) => (
              <IonItemSliding key={pkg.id}>
                <IonItem lines="full">
                  <PackageCard pkg={pkg} onStatusChange={handleStatusChange} />
                </IonItem>
                <IonItemOptions side="end">
                  <IonItemOption
                    color="success"
                    disabled={pkg.status === 'INSPECTED'}
                    onClick={() => handleStatusChange({ id: pkg.id, newStatus: 'INSPECTED' })}
                  >
                    <IonIcon slot="icon-only" icon={checkmarkCircleOutline} />
                  </IonItemOption>
                  <IonItemOption
                    color="danger"
                    disabled={pkg.status === 'REJECTED'}
                    onClick={() => handleStatusChange({ id: pkg.id, newStatus: 'REJECTED' })}
                  >
                    <IonIcon slot="icon-only" icon={closeCircleOutline} />
                  </IonItemOption>
                </IonItemOptions>
              </IonItemSliding>
            ))}
          </IonList>
        ) : (
          <div className="empty-state">
            <p>No hay paquetes que coincidan con la búsqueda.</p>
          </div>
        )}
      </IonContent>
    </IonPage>
  );
};

export default Home;
