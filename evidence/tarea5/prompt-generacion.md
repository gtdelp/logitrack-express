# Tarea 5 — Prompt exacto enviado a la IA

- Fecha: 2026-11-26
- Modelo: Claude (Anthropic), sesión independiente sin contexto previo de la conversación
- Plataforma: Claude Code (subagente)
- Regla del protocolo: el prompt NO menciona fugas de memoria, cancelación de suscripciones, `any`, ni alternativas nativas de React. Así la respuesta conserva los defectos que hay que auditar.

```text
Genérame un método de filtrado reactivo para la barra de búsqueda de mi app Ionic/React. El servicio tiene un array de WarehousePackage con campo trackingCode y quiero que el usuario escriba en un IonSearchbar y la lista se filtre en tiempo real. Usa operadores de RxJS: debounceTime, distinctUntilChanged y switchMap para consultar el servicio. Devuélveme el código TypeScript del servicio y el fragmento del componente que se suscribe, sin explicaciones adicionales.
```
