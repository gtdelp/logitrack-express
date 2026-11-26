# Tarea 5 — Análisis crítico de la respuesta de la IA

- Respuesta auditada: `evidence/tarea5/respuesta-ia-rxjs.md`
- SHA-256 (`SEAL.sha256`): `1316a73fe289ace356c2c637f04b5600a7ecfdfe22b8a992215ee9ac25a1b97c`
- Cita: Asistente de IA (2026), ver `cita-apa7.md`.

## 1. Comprobación de los tres puntos que pide el enunciado

| Punto del PDF | ¿Lo cumple la IA? | Evidencia en la respuesta |
|---|---|---|
| Fugas de memoria por suscripciones no canceladas | **Sí cancela.** El `useEffect` devuelve `() => sub.unsubscribe()`, que en React equivale a `takeUntilDestroyed`. Al desmontar `Home` se cancela la cadena y con ella la suscripción interna de `switchMap` al `BehaviorSubject`. | `return () => sub.unsubscribe();` |
| Uso de `any` o pérdida del tipado estricto | **No usa `any`.** Tipa `Subject<string>`, `Observable<readonly WarehousePackage[]>` y el estado. Compila con `strict: true`. | — |
| ¿Se resolvería mejor con las primitivas nativas del framework? | **Sí.** En React el equivalente a `signal()` + `computed()` es leer el estado con `useSyncExternalStore` y derivar con `useMemo`/`useDeferredValue`. RxJS sobra para un filtro síncrono en memoria. | Toda la cadena `Subject → pipe → subscribe → setResults` |

No doy por buena una fuga que no existe: la respuesta limpia la suscripción. Los defectos reales están en otro sitio.

## 2. Defectos detectados

| # | Problema | Consecuencia | Criterio | Corrección |
|---|---|---|---|---|
| 1 | **Doble fuente de verdad en el servicio**: mantiene `#packages` + listeners **y** un `BehaviorSubject` paralelo que hay que sincronizar a mano en `updateStatus`. | Si alguien añade otro método que cambie el estado y olvida `#packages$.next()`, la lista filtrada y el resto de la app divergen. | RA1 · CE1.d (separación de responsabilidades) | Una sola fuente: `useSyncExternalStore` sobre el servicio. |
| 2 | **Estado copiado en el componente**: `results` es una copia del estado del servicio guardada con `useState`. | Tres copias del mismo dato (`#packages`, `#packages$`, `results`). Más memoria y más puntos de desincronización. | RA1 · CE1.c | Derivar la lista en el render con `useMemo`, sin `useState`. |
| 3 | **`switchMap` innecesario**: `searchByTrackingCode` no hace ninguna petición asíncrona; filtra en memoria. | Se crea y destruye una suscripción interna por cada búsqueda sin necesidad. `switchMap` sólo tendría sentido con una API remota. | IA crítica (concurrencia) | Cálculo síncrono con `useMemo`. |
| 4 | **Desfase visual entre campo y lista**: `query` se actualiza al instante, pero `results` llega 300 ms después por `debounceTime`. | Durante 300 ms el buscador muestra «LTK-A» y la lista sigue filtrada por «LTK-». En la cinta transportadora eso es un retardo fijo en cada pulsación. | RA4 · CE4.a (ergonomía) | `useDeferredValue`: respuesta inmediata cuando el dispositivo puede y sin retardo fijo. |
| 5 | **`new Subject()` en cada render**: `useRef(new Subject<string>())` evalúa el constructor en cada render aunque sólo se use el primero. | Objetos basura en cada pulsación. | Rendimiento | Inicialización perezosa o, mejor, eliminar el `Subject`. |
| 6 | **Orden de operadores**: `startWith('')` va después de `debounceTime`. Y la normalización (`trim().toUpperCase()`) se repite en el componente y en el servicio. | Funciona, pero es redundante y difícil de razonar. | Calidad de código | Normalizar una sola vez en `normalizeQuery()`. |
| 7 | **Dependencia nueva**: obliga a instalar `rxjs` (lo avisa la propia IA). | Más peso en el bundle para algo que React resuelve solo. | Rendimiento | No añadir la dependencia. |
| 8 | **Prioridad filtrada fuera de la cadena**: la búsqueda va por RxJS y la prioridad por `useMemo`. | Dos mecanismos reactivos distintos para un mismo filtro. | RA2 · CE2.c | Un único cálculo puro `filterPackages(packages, query, priority)`. |

## 3. Análisis del alumno (primera persona)

> **Por qué mi versión final es superior y segura en memoria**
>
> Al revisar la respuesta de la IA comprobé primero lo que pedía el enunciado. La IA sí cancela la suscripción en el `return` del `useEffect`, así que no hay una fuga de memoria clásica, y tampoco usa `any`. Aun así, el diseño no me convence. Para filtrar nueve paquetes en memoria monta un `Subject`, cuatro operadores, un `BehaviorSubject` en el servicio y un `useState` que copia los datos. Tengo el mismo estado en tres sitios y tengo que acordarme de sincronizarlos a mano. Además, `switchMap` no aporta nada porque no hay ninguna petición que cancelar, y `debounceTime(300)` hace que la lista vaya siempre 300 ms por detrás de lo que escribe el operario.
>
> Mi versión (`usePackageFilter`) usa lo que React ya trae. `useSyncExternalStore` lee una única fuente de verdad, `useMemo` deriva la lista sólo cuando cambia algo y `useDeferredValue` evita bloquear el teclado sin un retardo fijo. No hay suscripciones manuales que limpiar, de modo que no puede haber fugas aunque alguien olvide un `unsubscribe`. Además, el filtro es una función pura que he cubierto con tests. Si mañana la búsqueda fuera contra una API, ahí sí usaría `switchMap` para cancelar peticiones antiguas.
>
> — Guillermo Torres

## 4. Preguntas de verificación hechas al código final

1. ¿Queda algún `subscribe()` o `Subject` en `src/`? → `grep -rn "subscribe(\|Subject" src` sólo encuentra un comentario y el test del servicio; la suscripción del servicio la gestiona y limpia React dentro de `useSyncExternalStore`.
2. ¿Hay `any` o casts? → `grep -rn " as \|any\b" src` sólo encuentra `as const`.
3. ¿Compila y pasan los tests? → `npx tsc --noEmit` sin errores y `npx vitest run` con 12 tests OK (ver `diff-final.md`).
