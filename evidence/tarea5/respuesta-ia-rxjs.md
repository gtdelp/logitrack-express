Aviso para quien me invocó (no forma parte del código): `rxjs` no figura en package.json, así que hay que instalarlo con `npm i rxjs`. El código usa los nombres reales del proyecto (`PackageService`, `packageService`, `WarehousePackage`, `Home.tsx`). No he modificado ningún archivo.

**src/services/package.service.ts** (añadidos sobre la clase existente)

```ts
import { useSyncExternalStore } from 'react';
import { BehaviorSubject, type Observable, map } from 'rxjs';

// ...imports de modelos y MOCK_PACKAGES sin cambios...

type Listener = () => void;

export class PackageService {
  #packages: readonly WarehousePackage[];
  readonly #listeners = new Set<Listener>();
  readonly #packages$: BehaviorSubject<readonly WarehousePackage[]>;

  constructor(initial: readonly WarehousePackage[] = MOCK_PACKAGES) {
    const invalid = initial.find((p) => !isValidTrackingCode(p.trackingCode));
    if (invalid) {
      throw new Error(`Código de seguimiento no válido: ${invalid.trackingCode}`);
    }
    this.#packages = initial;
    this.#packages$ = new BehaviorSubject<readonly WarehousePackage[]>(initial);
  }

  /** Flujo de solo lectura con el estado actual y sus cambios. */
  readonly packages$ = (): Observable<readonly WarehousePackage[]> => this.#packages$.asObservable();

  /**
   * Búsqueda reactiva por trackingCode (sin distinguir mayúsculas).
   * Vuelve a emitir si cambia el estado mientras la búsqueda sigue activa.
   */
  searchByTrackingCode(term: string): Observable<readonly WarehousePackage[]> {
    const needle = term.trim().toUpperCase();
    return this.#packages$.pipe(
      map((list) =>
        needle === '' ? list : list.filter((p) => p.trackingCode.toUpperCase().includes(needle)),
      ),
    );
  }

  getSnapshot = (): readonly WarehousePackage[] => this.#packages;

  subscribe = (listener: Listener): (() => void) => {
    this.#listeners.add(listener);
    return () => this.#listeners.delete(listener);
  };

  updateStatus(id: string, next: PackageStatus): boolean {
    const current = this.#packages.find((p) => p.id === id);
    if (!current || current.status === next) {
      return false;
    }
    this.#packages = Object.freeze(
      this.#packages.map((p) => (p.id === id ? { ...p, status: next, timestamp: new Date() } : p)),
    );
    this.#packages$.next(this.#packages);
    this.#listeners.forEach((notify) => notify());
    return true;
  }
}

export const packageService = new PackageService();

export function usePackages(service: PackageService = packageService): readonly WarehousePackage[] {
  return useSyncExternalStore(service.subscribe, service.getSnapshot);
}
```

**src/pages/Home.tsx** (fragmento del componente)

```tsx
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Subject, debounceTime, distinctUntilChanged, map, startWith, switchMap } from 'rxjs';
import type { WarehousePackage } from '../models/package.model';
import { packageService } from '../services/package.service';

const Home: React.FC = () => {
  const [priority, setPriority] = useState<PriorityFilter>('ALL');
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<readonly WarehousePackage[]>(() =>
    packageService.getSnapshot(),
  );
  const search$ = useRef(new Subject<string>()).current;

  useEffect(() => {
    const sub = search$
      .pipe(
        debounceTime(300),
        map((term) => term.trim().toUpperCase()),
        startWith(''),
        distinctUntilChanged(),
        switchMap((term) => packageService.searchByTrackingCode(term)),
      )
      .subscribe(setResults);
    return () => sub.unsubscribe();
  }, [search$]);

  const visible = useMemo(
    () => results.filter((p) => priority === 'ALL' || p.priority === priority),
    [results, priority],
  );

  const handleSearch = useCallback(
    (value: string) => {
      setQuery(value);
      search$.next(value);
    },
    [search$],
  );

  // ...

  return (
    // ...
    <IonToolbar>
      <IonSearchbar
        placeholder="Buscar por código LTK-XXXX-ES"
        value={query}
        onIonInput={(e) => handleSearch(e.detail.value ?? '')}
      />
    </IonToolbar>
    // ... el resto del JSX usa `visible` igual que ahora
  );
};
```
