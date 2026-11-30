"""Genera la memoria DI_P1 sobre ANEXO_Plantilla-proyecto alumnado_2026.docx.

Uso:  python scripts/memoria/build_memoria.py
Lee memoria/plantilla.docx y memoria/config.json; escribe memoria/DI_P1_TorresGuillermo.docx.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

sys.path.insert(0, str(Path(__file__).parent))
from docx_helpers import Writer, clone_paragraph_after, set_paragraph_text, setup_styles  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MEM = ROOT / 'memoria'
CFG = json.loads((MEM / 'config.json').read_text(encoding='utf-8'))
GITHUB = CFG.get('github_url') or 'Incluido en el .zip de entrega: `logitrack-express.bundle` (repositorio Git con todo el historial)'
VERCEL = CFG.get('vercel_url') or '[PENDIENTE: URL de Vercel]'
SEAL = (ROOT / 'evidence/tarea5/SEAL.sha256').read_text(encoding='utf-8').split()[0]
CAP = 'evidence/capturas/'

doc = docx.Document(str(MEM / 'plantilla.docx'))
setup_styles(doc)
# El logo de la cabecera de la plantilla invade el cuerpo con el margen original (1,84 cm).
from docx.shared import Cm  # noqa: E402
for sec in doc.sections:
    sec.top_margin = Cm(3.2)
P = doc.paragraphs

# ------------------------------------------------------------------ PORTADA
set_paragraph_text(P[11], 'LOGITRACK EXPRESS')
set_paragraph_text(P[12], 'Construcción de interfaces híbridas reactivas y accesibles con Ionic + React')
abstract = (
    'Este proyecto desarrolla la interfaz móvil/tablet de LogiTrack Express, una empresa de logística que necesita '
    'que sus operarios de almacén reciban, inspeccionen y clasifiquen paquetes en la cinta transportadora. '
    'La aplicación se ha construido con Ionic 9 y React 19 sobre TypeScript estricto, con una arquitectura por capas '
    '(modelo, servicio de estado inmutable, página y componente reutilizable). Se ha auditado con Lighthouse y '
    'corregido hasta alcanzar 100/100 en accesibilidad (WCAG 2.1 AA), se ha analizado de forma crítica un código '
    'generado por IA para el filtrado reactivo y se ha sustituido por una solución sin suscripciones manuales. '
    'Por último, se ha contenerizado con Docker, desplegado en un AWS emulado (LocalStack), automatizado con GitHub '
    'Actions y publicado en Vercel.'
)
set_paragraph_text(P[17], 'ABSTRACT')
abs_par = clone_paragraph_after(P[17], abstract)
abs_par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for r in abs_par.runs:
    r.font.size = Pt(10.5)
    r.bold = False
# Líneas vacías de la plantilla que sobran ahora que el ABSTRACT tiene texto (la portada cabe en una página).
for i in (2, 3, 13, 14, 15, 16, 18, 19, 20, 21):
    P[i]._p.getparent().remove(P[i]._p)
set_paragraph_text(P[22], 'Nombre del alumno o de la alumna: Guillermo Torres')
set_paragraph_text(P[23], 'Curso académico: 2026/2027 · 2º DAM')
set_paragraph_text(P[24], 'Tutora/Tutor del proyecto: Carmelo')

# Se elimina el esqueleto del índice de la plantilla (párrafo 25 en adelante) para escribir la memoria real.
body = doc.element.body
start = P[25]._p
node = start
while node is not None:
    nxt = node.getnext()
    if node.tag.endswith('}sectPr'):
        break
    body.remove(node)
    node = nxt

w = Writer(doc, ROOT)
w.page_break()

# ------------------------------------------------------------------ FICHA + ENLACES
w.h1('FICHA DEL PROYECTO')
w.table(
    ['Campo', 'Valor'],
    [
        ['Módulo', 'Desarrollo de Interfaces (0488)'],
        ['Ciclo', 'CFGS Desarrollo de Aplicaciones Multiplataforma (DAM), 2º curso'],
        ['Actividad', 'Actividad 2 · Construcción de interfaces híbridas reactivas y accesibles'],
        ['Evaluación', '1ª Evaluación · Curso 2026/2027'],
        ['Alumno', 'Guillermo Torres'],
        ['Tutor', 'Carmelo'],
        ['Stack', 'Ionic 9 · React 19 · TypeScript 5.9 (strict) · Vite 8 · Node.js 24 LTS · Docker · LocalStack · GitHub Actions · Vercel'],
    ],
    [4, 12],
)
w.h2('Enlaces y evidencias de evaluación')
w.table(
    ['Recurso', 'Enlace', 'Descripción'],
    [
        ['Repositorio Git', GITHUB, 'Código fuente, historial Git Flow (main, develop, feature/*) y carpeta `evidence/` con todas las evidencias. También va en el .zip como `logitrack-express.bundle`.'],
        ['Despliegue en producción (Vercel)', VERCEL, 'Compilado en los servidores de Vercel y servido por su CDN, accesible desde cualquier navegador. Lighthouse en producción: 90 · 100 · 100 · 100.'],
        ['Despliegue local (Docker)', 'http://localhost:8080', 'Imagen nginx generada con `docker compose up --build -d`.'],
        ['AWS emulado (LocalStack S3)', 'http://logitrack-express.s3-website.localhost.localstack.cloud:4566/', 'Mismo build publicado como sitio estático en un bucket S3 de LocalStack.'],
    ],
    [3.6, 6.2, 6.2],
)
w.p(
    '_Nota de integridad: todos los datos de paquetes son sintéticos. No hay credenciales reales en el repositorio; '
    'LocalStack usa las claves ficticias `test/test`._',
    size=9.5,
)
w.page_break()

# ------------------------------------------------------------------ ÍNDICE
w.h1('ÍNDICE PAGINADO')
w.toc()
w.page_break()

# ------------------------------------------------------------------ 1
w.h1('1. JUSTIFICACIÓN DEL PROYECTO')
w.p(
    'En un almacén logístico el operario trabaja de pie, con prisa, a menudo con guantes y con poca luz. Cada segundo '
    'que tarda en encontrar un paquete o en marcarlo como inspeccionado se multiplica por miles de bultos al día. '
    'Por eso la interfaz de LogiTrack Express tiene que ser rápida, legible en entornos oscuros y usable con '
    'cualquier capacidad, también con lector de pantalla o sólo con teclado.'
)
w.p(
    'La actividad cubre los cuatro resultados de aprendizaje del módulo que más pesan en la práctica: aplicar un '
    'patrón arquitectónico con separación de responsabilidades (RA1), generar la interfaz con sintaxis declarativa y '
    'enlace de datos (RA2), crear componentes visuales reutilizables con propiedades y eventos (RA3) y diseñar '
    'atendiendo a la usabilidad y la accesibilidad (RA4). A ello se suma un uso crítico de la IA generativa, que hoy '
    'forma parte del trabajo diario de cualquier desarrollador y que exige saber auditar lo que propone.'
)
w.p(
    'Además del enunciado, el proyecto incluye un despliegue local con contenedores y un AWS emulado, un pipeline de '
    'integración continua y un despliegue público. Así la aplicación no se queda en `ionic serve`: se puede '
    'reproducir en cualquier máquina y la puede abrir cualquiera desde el navegador.'
)

# ------------------------------------------------------------------ 2
w.h1('2. INTRODUCCIÓN')
w.p(
    'El enunciado de la actividad (Desarrollo de Interfaces, 2026) plantea la aplicación con Ionic y Angular. '
    'Por decisión del alumno, el proyecto se ha desarrollado con **Ionic + React**. Ionic es agnóstico del framework '
    '(Ionic, s.f.-a), así que se conservan todos los componentes que pide el enunciado (`IonHeader`, `IonToolbar`, '
    '`IonSearchbar`, `IonList`, `IonItemSliding`, `IonBadge`, `IonButton`) y cada mecanismo de Angular se traduce a '
    'su equivalente idiomático en React. La Tabla 1 recoge esa correspondencia para que cada criterio de la rúbrica '
    'siga siendo evaluable.'
)
w.table(
    ['Requisito del enunciado (Angular)', 'Implementación en React', 'Dónde'],
    [
        ['Standalone Components, sin NgModule', 'Componentes función de React, sin módulos', '`src/pages`, `src/components`'],
        ['PackageService con Signals', 'Clase `PackageService` con estado privado congelado + `useSyncExternalStore`', '`src/services/package.service.ts`'],
        ['`@for` / `@if` / `@empty`', '`array.map()` y renderizado condicional (`? :`) con estado vacío', '`src/pages/Home.tsx`'],
        ['Interpolación y property binding', 'Expresiones JSX `{...}` y `className` dinámico por estado', '`src/components/PackageCard.tsx`'],
        ['`@Input()` / `input()`', 'Prop tipada `pkg: WarehousePackage` (`readonly`)', '`PackageCardProps`'],
        ['`@Output() statusChange`', 'Callback tipado `onStatusChange({ id, newStatus })`', '`PackageCardProps`'],
        ['`takeUntilDestroyed`', 'Función de limpieza de `useEffect` (o no suscribirse)', 'Tarea 5'],
        ['`signal()` + `computed()`', '`useState`/`useSyncExternalStore` + `useMemo`/`useDeferredValue`', '`src/hooks/usePackageFilter.ts`'],
        ['`strict: true` en tsconfig', '`strict: true` + `noUnusedLocals`, `noUnusedParameters`, `noImplicitReturns`', '`tsconfig.json`'],
    ],
    [5.2, 6.8, 4.0],
    caption='Correspondencia entre los requisitos del enunciado y la implementación con Ionic + React.',
)
w.p(
    'La memoria sigue la plantilla del centro. El apartado 4.3 recorre las cinco tareas con el formato «explicación → '
    'código fuente → evidencia», e incluye también el despliegue local con CI/CD y el despliegue en Vercel. '
    'Cada evidencia remite a un archivo del repositorio, dentro de la carpeta `evidence/`.'
)

# ------------------------------------------------------------------ 3
w.h1('3. OBJETIVOS')
w.h2('A. Objetivo general')
w.p(
    'Construir y desplegar una interfaz híbrida, reactiva y accesible (WCAG 2.1 AA) para la recepción, inspección y '
    'clasificación de paquetes, con una arquitectura desacoplada y verificable.'
)
w.h2('B. Objetivos específicos')
w.bullets(
    [
        '**OE1 (Tarea 1, RA1):** crear el proyecto con Ionic CLI y modelar `WarehousePackage` y `PackageService` con TypeScript estricto y estado inmutable.',
        '**OE2 (Tarea 2, RA2):** diseñar la vista principal de forma declarativa, con filtro de prioridad, búsqueda en tiempo real, lista deslizable y estado vacío.',
        '**OE3 (Tarea 3, RA3):** encapsular la tarjeta de paquete en un componente reutilizable que recibe datos y emite eventos sin conocer el servicio.',
        '**OE4 (Tarea 4, RA4):** auditar con Lighthouse, documentar los incumplimientos WCAG y corregirlos hasta 100/100.',
        '**OE5 (Tarea 5):** pedir a una IA un filtro con RxJS, auditar su respuesta y sustituirla por una versión superior y segura en memoria.',
        '**OE6 (despliegue):** contenerizar la aplicación, desplegarla en un AWS emulado (LocalStack), automatizar la integración continua y publicarla en Vercel.',
    ]
)

# ------------------------------------------------------------------ 4
w.h1('4. DESARROLLO')
w.h2('4.1 Fundamentación teórica')
w.h3('Arquitectura por capas (Component-Driven / MVVM)')
w.p(
    'La aplicación separa cuatro capas con dependencias en un solo sentido: **modelo** (tipos de dominio) → '
    '**servicio** (estado y reglas) → **página** (contenedor que orquesta) → **componente** (presentación pura). '
    'Es la idea del MVVM aplicada a componentes: la página hace de _ViewModel_, porque lee el estado, deriva lo que '
    'se ve y traduce las intenciones del usuario en llamadas al servicio. El componente hijo no sabe de dónde vienen '
    'los datos, y por eso es reutilizable.'
)
w.h3('Estado inmutable y suscripción externa')
w.p(
    'El servicio nunca modifica su array: cada cambio crea uno nuevo congelado con `Object.freeze`. React lee ese '
    'almacén externo con `useSyncExternalStore`, el mecanismo oficial para suscribirse a estado que vive fuera de '
    'los componentes (Meta Open Source, s.f.-c). Como la referencia sólo cambia cuando cambia el dato, React puede '
    'comparar por identidad y re-renderizar lo justo. Es el mismo principio que siguen los Signals de Angular.'
)
w.h3('Renderizado declarativo y estado derivado')
w.p(
    'La vista describe _qué_ se ve para un estado dado, no _cómo_ se modifica el DOM. Los datos filtrados no se '
    'guardan: se derivan en cada render con `useMemo`, y `useDeferredValue` deja que React priorice la escritura '
    'en el buscador frente al recálculo de la lista (Meta Open Source, s.f.-a, s.f.-b). Es el equivalente de '
    '`computed()` sin suscripciones manuales.'
)
w.h3('Programación reactiva con RxJS')
w.p(
    'RxJS modela flujos de eventos con operadores como `debounceTime`, `distinctUntilChanged` y `switchMap` (RxJS, s.f.). '
    'Toda suscripción se tiene que cancelar cuando el componente desaparece. Si no se cancela, el flujo sigue vivo y '
    'retiene memoria. En la Tarea 5 se evalúa cuándo compensa esta herramienta y cuándo sobra.'
)
w.h3('Accesibilidad WCAG 2.1 AA')
w.p(
    'Las Pautas de Accesibilidad para el Contenido Web 2.1 se organizan en cuatro principios: perceptible, operable, '
    'comprensible y robusto (World Wide Web Consortium [W3C], 2018). Para esta interfaz son clave el contraste mínimo '
    '(1.4.3), el contraste no textual (1.4.11), el nombre accesible de los controles (4.1.2), el foco visible (2.4.7) '
    'y los mensajes de estado (4.1.3). Lighthouse automatiza parte de la revisión con el motor axe (Google, s.f.), '
    'pero no sustituye a la revisión manual.'
)
w.h3('Contenedores, nube emulada e integración continua')
w.p(
    'Docker empaqueta la aplicación y su servidor en una imagen reproducible, y Docker Compose orquesta varios '
    'servicios a la vez (Docker Inc., s.f.). LocalStack emula los servicios de AWS en local, así que se puede probar '
    'un despliegue en S3 sin cuenta ni coste (LocalStack, s.f.). GitHub Actions ejecuta el pipeline en cada push '
    '(GitHub, s.f.), y Vercel publica el build estático con reescrituras para una SPA (Vercel, s.f.).'
)

# 4.2
w.h2('4.2 Materiales y métodos')
w.table(
    ['Herramienta', 'Versión', 'Uso'],
    [
        ['Ionic CLI', '7.2.1', 'Andamiaje del proyecto (`ionic start ... --type=react`) y `ionic serve`'],
        ['@ionic/react · ionicons', '9.0.14 · 8.1.1', 'Componentes de interfaz e iconos'],
        ['React · React Router', '19.0.0 · 6.30.6', 'Renderizado declarativo y enrutado'],
        ['TypeScript', '5.9.3', 'Tipado estricto (`strict: true`)'],
        ['Vite · Vitest', '8.4.0 · 5.1.2', 'Build de producción y tests unitarios'],
        ['Node.js', '26.9.0 (local) · 24 LTS (Docker/CI/Vercel)', 'Entorno de ejecución'],
        ['Google Chrome · Lighthouse', '158 · 12.8.2', 'DevTools, emulación móvil y auditoría'],
        ['Playwright', '1.65.1', 'Capturas automatizadas y test e2e'],
        ['Docker · LocalStack', '29.1.3 · 4.9', 'Contenedores y AWS S3 emulado'],
        ['Git · GitHub Actions · Vercel', '2.38 · v4 actions · Hobby', 'Control de versiones, CI/CD y producción'],
        ['IA generativa', 'Asistente de código basado en LLM', 'Tarea 5'],
    ],
    [4.4, 4.2, 7.4],
    caption='Materiales: herramientas y versiones utilizadas.',
)
w.p('**Metodología.** El trabajo se ha organizado en iteraciones cortas, una por tarea, con estas prácticas:')
w.bullets(
    [
        '**Git Flow:** rama `develop` de integración y una rama `feature/*` por tarea, fusionadas con `--no-ff` para que el historial muestre cada entrega (Anexo D).',
        '**Conventional Commits:** mensajes `feat`, `fix`, `refactor`, `ci`, `perf` y `docs`, con el alcance de la tarea (`feat(t1): ...`).',
        '**Verificación continua:** `npx tsc --noEmit`, `npx vitest run` y `npm run build` antes de cerrar cada rama. El proyecto tiene 21 tests unitarios.',
        '**Accesibilidad «auditar antes de corregir»:** la versión de las tareas 2 y 3 se etiquetó (`t3-antes-a11y`) y se auditó tal cual. Las correcciones van en su propia rama.',
        '**Evidencias reproducibles:** las capturas se generan con scripts (`scripts/evidencias/`) sobre Chrome real. Las de terminal muestran la salida real del comando, guardada en `evidence/`.',
        '**Estrategia de búsqueda:** sólo documentación oficial (React, Ionic, W3C, Google, Docker, LocalStack, GitHub, Vercel, RxJS, TypeScript), citada en APA 7 según la guía del centro.',
    ]
)

# 4.3
w.h2('4.3 Resultados y análisis')

# ---- T1
w.h3('4.3.1 Tarea 1 · Andamiaje, arquitectura y modelo de datos (RA1 · CE1.c, CE1.d)')
w.p(
    'El proyecto se generó con la plantilla _blank_ de Ionic para React. La Figura 1 muestra la salida real del '
    'comando: descarga de la plantilla, instalación de dependencias, integración de Capacitor y commit inicial.'
)
w.figure(CAP + 't1-terminal-ionic-start.png', 'Terminal: creación del proyecto con `ionic start logitrack-express blank --type=react`.', 15.5)
w.p(
    'El modelo usa uniones literales derivadas de constantes (`as const`). Así el catálogo de prioridades y estados '
    'existe una sola vez y sirve tanto para el tipo como para pintar el selector. Todos los campos son `readonly`: '
    'un paquete no se modifica, se sustituye.'
)
w.code_file('Modelo de dominio WarehousePackage', 'src/models/package.model.ts', 8, 37)
w.p(
    'El servicio guarda el estado en un campo privado (`#packages`), valida el formato `LTK-XXXX-ES` al construirse y '
    'expone tres cosas: una instantánea inmutable, una suscripción y `updateStatus`, que devuelve `false` si el '
    'cambio no procede. El hook `usePackages` conecta el servicio con React.'
)
w.code_file('PackageService: estado privado inmutable y suscripción', 'src/services/package.service.ts', 98, 148)
w.code('Configuración estricta de TypeScript (`tsconfig.json`, extracto)', '"strict": true,\n"noUnusedLocals": true,\n"noUnusedParameters": true,\n"noImplicitReturns": true,\n"noFallthroughCasesInSwitch": true,', 'JSON')
w.p(
    'La compilación estricta y los tests pasan sin errores (Figura 2). Los tests comprueban que los datos de prueba '
    'cubren las nueve combinaciones de prioridad y estado, que el formato del código es válido y que `updateStatus` '
    'no muta el estado anterior.'
)
w.figure(CAP + 't1-terminal-tsc-vitest.png', 'Terminal: `npx tsc --noEmit` sin errores y 21 tests superados con Vitest.', 15.5)
w.figure(CAP + 't1-ionic-serve-escritorio.png', 'Aplicación en ejecución local con `ionic serve` (servidor Vite en el puerto 8110).', 14)
w.figure(CAP + 't1-devtools-inspector.png', 'Chrome con DevTools: inspector de elementos con la aplicación en emulación móvil (`<html lang="es">`).', 15.5)
w.p(
    '**Análisis.** Con `strict` activo el compilador exige tipar todo de forma explícita (Microsoft, s.f.). No existe ningún `any`, `@ts-ignore` ni _non-null assertion_ en `src/`. Se comprobó con `grep`, y la '
    'aserción `container!` que traía la plantilla se sustituyó por una comprobación explícita. La lógica de negocio '
    'vive en el servicio, y la vista no contiene reglas de dominio.'
)

# ---- T2
w.h3('4.3.2 Tarea 2 · Vista declarativa y enlace de datos (RA2 · CE2.b, CE2.c)')
w.p(
    'La página `Home` compone la cabecera corporativa con `IonHeader`, `IonToolbar` y un `IonSelect` de prioridad '
    'con etiqueta visible. En una segunda barra va el `IonSearchbar`, y debajo, la lista. La lista se pinta con '
    '`map()` (equivalente a `@for`, con `key` estable por `id`). El operador condicional muestra el estado vacío '
    '(equivalente a `@if` / `@empty`). Cada fila es un `IonItemSliding` con acciones rápidas al deslizar (Ionic, s.f.-b).'
)
w.code_file('Plantilla declarativa de la página principal', 'src/pages/Home.tsx', 43, 117, 'TSX')
w.p(
    'El buscador y el selector son **componentes controlados**, el equivalente en React del enlace bidireccional '
    '(`[(ngModel)]`). Su valor se lee del estado (_property binding_) y sus eventos `onIonInput` / `onIonChange` lo '
    'actualizan (_event binding_), así que vista y estado están siempre sincronizados. La interpolación '
    '`{pkg.trackingCode}` y el `className` dinámico (`package-card--${status}`) cambian el borde y las insignias '
    'según el estado del paquete.'
)
w.figures_row(
    [
        (CAP + 't2-movil-lista.png', 'Lista en emulación Pixel 7 con los tres estados.'),
        (CAP + 't2-movil-filtro-critica.png', 'Filtro de prioridad «Crítica».'),
        (CAP + 't2-movil-busqueda.png', 'Búsqueda en tiempo real «c3d4».'),
    ],
    5.0,
)
w.figures_row(
    [
        (CAP + 't2-movil-estado-vacio.png', 'Estado vacío (equivalente a `@empty`).'),
        (CAP + 't2-movil-item-sliding.png', 'Opciones de `IonItemSliding` abiertas.'),
    ],
    5.0,
)
w.figure(
    CAP + 't2-devtools-consola.png',
    'Chrome DevTools en modo dispositivo (ancho y user agent de Pixel 7, 412 px) con el panel Console: sin errores ni advertencias de renderizado («No issues»; sólo el aviso informativo de React DevTools).',
    15.5,
)
w.p(
    '**Análisis.** Al principio la consola mostraba dos advertencias de React Router sobre la migración a la v7. Se '
    'eliminaron activando sus _future flags_ en `IonReactRouter`, y desde entonces la consola está limpia (Figura 11). '
    'El script de capturas registró los mensajes de consola de toda la sesión: 0 errores y 0 advertencias '
    '(`evidence/tarea2/consola-playwright.json`).'
)

# ---- T3
w.h3('4.3.3 Tarea 3 · Componente visual reutilizable (RA3 · CE3.b, CE3.c)')
w.p(
    '`PackageCard` es un componente presentacional puro. Recibe el paquete por props y comunica la intención del '
    'operario mediante `onStatusChange`, con la misma forma `{ id, newStatus }` que el `@Output()` del enunciado. '
    'No importa el servicio, no tiene estado propio y sus dos `IonButton` usan los iconos pedidos. Cada botón se '
    'desactiva cuando el paquete ya está en ese estado.'
)
w.code_file('Componente hijo PackageCard', 'src/components/PackageCard.tsx', 1, 63, 'TSX')
w.code(
    'Integración en el componente padre (`src/pages/Home.tsx`, extracto)',
    "// El padre es el único que habla con el servicio: el hijo sólo emite.\n"
    "const handleStatusChange = useCallback(({ id, newStatus }: StatusChangeEvent) => {\n"
    "  packageService.updateStatus(id, newStatus);\n"
    "}, []);\n\n"
    "{visible.map((pkg) => (\n"
    "  <IonItemSliding key={pkg.id}>\n"
    "    <IonItem lines=\"full\">\n"
    "      <PackageCard pkg={pkg} onStatusChange={handleStatusChange} />\n"
    "    </IonItem>\n"
    "    ...\n"
    "  </IonItemSliding>\n"
    "))}",
    'TSX',
)
w.figures_row(
    [
        (CAP + 't3-antes.png', 'Antes: LTK-G7H8-ES «En tránsito» (borde azul).'),
        (CAP + 't3-despues.png', 'Después de pulsar ✓: «Inspeccionado» (borde verde, botón ✓ desactivado).'),
    ],
    6.2,
)
w.code_file('Pruebas del contrato del componente (props y evento)', 'src/components/PackageCard.test.tsx', 25, 47, 'TSX')
w.p(
    '**Análisis.** El flujo es: pulsación en el hijo → evento al padre → `updateStatus` crea un estado nuevo → el '
    'servicio avisa → `useSyncExternalStore` re-renderiza. No hay estado duplicado entre padre e hijo, y el '
    'componente se podría reutilizar en otra pantalla (por ejemplo, un histórico) sin cambiar ni una línea. '
    '`useCallback` mantiene estable la referencia del manejador entre renders.'
)

# ---- T4
w.h3('4.3.4 Tarea 4 · Auditoría y adaptación de accesibilidad WCAG 2.1 AA (RA4 · CE4.a, CE4.b, CE4.c)')
w.p(
    'Se auditó el build de producción (`vite preview`) con Lighthouse 12.8.2 en emulación móvil. La primera ejecución, '
    'sobre la versión etiquetada `t3-antes-a11y`, obtuvo **84/100** con tres auditorías fallidas.'
)
w.figure(CAP + 't4-lighthouse-inicial-puntuacion.png', 'Lighthouse inicial: Accesibilidad 84/100 (`evidence/tarea4/lighthouse-inicial.report.html`).', 15)
w.figure(CAP + 't4-lighthouse-inicial-button-name.png', 'Fallo `button-name`: 12 botones de solo icono sin nombre accesible.', 15)
w.figure(CAP + 't4-lighthouse-inicial-color-contrast.png', 'Fallo `color-contrast`: insignias y texto secundario por debajo de 4.5:1.', 15)
w.figure(CAP + 't4-lighthouse-inicial-meta-viewport.png', 'Fallo `meta-viewport`: zoom bloqueado con `maximum-scale=1.0, user-scalable=no`.', 15)
w.table(
    ['Problema', 'Criterio WCAG', 'Antes', 'Solución implementada'],
    [
        ['Botones de solo icono sin nombre', '**4.1.2** Nombre, función, valor (A)', 'Lector: «botón»', '`aria-label` con el código («Marcar LTK-A1B2-ES como inspeccionado») e icono `aria-hidden`'],
        ['Contraste de insignias y texto secundario', '**1.4.3** Contraste mínimo (AA)', '2.67:1 – 3.68:1', 'Texto blanco sobre fondos saturados (6.54 – 9.08:1); secundario `#b8c0cc` (9.09:1)'],
        ['Zoom bloqueado', '**1.4.4** Cambio de tamaño del texto (AA)', '`user-scalable=no`', 'Viewport sin `maximum-scale` ni `user-scalable`'],
        ['Idioma del documento', '**3.1.1** Idioma de la página (A)', '`lang="en"`', '`lang="es"`'],
        ['Foco poco visible en tema oscuro', '**2.4.7** Foco visible (AA)', 'Anillo apenas visible', 'Contorno de 3 px `#ffd54f` (11.8:1), también en el Shadow DOM'],
        ['Resultado del filtro no anunciado', '**4.1.3** Mensajes de estado (AA)', 'Cambio silencioso', '`role="status"` + `aria-live="polite"` con el recuento'],
        ['Bordes de estado poco visibles', '**1.4.11** Contraste no textual (AA)', '2.6:1', 'Bordes con contraste ≥ 4.78:1'],
        ['Objetivos táctiles pequeños', '**2.5.8** Tamaño del objetivo', '≈ 36 px', 'Botones de 48 × 48 px (uso con guantes)'],
        ['Animaciones sin control', '**2.3.3** (buena práctica)', 'Siempre animado', 'Sin animaciones si `prefers-reduced-motion`'],
    ],
    [3.6, 3.6, 2.6, 6.2],
    caption='Tabla comparativa de incumplimientos y correcciones (detalle en `evidence/tarea4/wcag-table.md`).',
    size=8.5,
)
w.code(
    'Corrección 4.1.2 en el componente (`src/components/PackageCard.tsx`, extracto)',
    "<IonButton\n  fill=\"clear\"\n  color=\"success\"\n  aria-label={`Marcar ${pkg.trackingCode} como inspeccionado`}\n"
    "  disabled={pkg.status === 'INSPECTED'}\n  onClick={() => emit('INSPECTED')}\n>\n"
    "  <IonIcon slot=\"icon-only\" icon={checkmarkCircleOutline} aria-hidden=\"true\" />\n</IonButton>",
    'TSX',
)
w.code_file('Tokens de accesibilidad y foco visible', 'src/theme/variables.css', 4, 25, 'CSS')
w.figure(CAP + 't4-lighthouse-final-puntuacion.png', 'Lighthouse final: Accesibilidad 100/100 (además Best Practices 100 y SEO 100).', 15)
w.figure(CAP + 't4-foco-teclado.png', 'Navegación con teclado: foco visible de 3 px sobre el botón de rechazo.', 6.5)
w.p(
    '**Análisis.** Las tres auditorías que fallaban pasan, y la puntuación sube de 84 a **100/100**, con su JSON y '
    'su HTML archivados. Lighthouse no lo detecta todo, así que la revisión manual añadió seis mejoras más (idioma, '
    'foco, región viva, contraste no textual, tamaño táctil y movimiento reducido). El estado del paquete nunca '
    'depende sólo del color, porque cada insignia lleva su texto (WCAG 1.4.1). El pipeline de CI repite la auditoría '
    'en cada push y falla si la nota baja de 100.'
)

# ---- T5
w.h3('4.3.5 Tarea 5 · Interacción con IA: auditoría crítica y refactorización reactiva (15 %)')
w.p(
    'Para que la respuesta de la IA fuera auditable, el prompt no daba pistas sobre fugas de memoria, tipado ni '
    'alternativas nativas. La respuesta se guardó literal y se selló con SHA-256 antes de analizarla, para demostrar '
    'que no se ha retocado.'
)
w.code(
    'Prompt exacto enviado a la IA (`evidence/tarea5/prompt-generacion.md`)',
    'Genérame un método de filtrado reactivo para la barra de búsqueda de mi app Ionic/React. El servicio tiene un\n'
    'array de WarehousePackage con campo trackingCode y quiero que el usuario escriba en un IonSearchbar y la lista\n'
    'se filtre en tiempo real. Usa operadores de RxJS: debounceTime, distinctUntilChanged y switchMap para consultar\n'
    'el servicio. Devuélveme el código TypeScript del servicio y el fragmento del componente que se suscribe, sin\n'
    'explicaciones adicionales.',
    'Prompt',
)
w.p(
    f'La respuesta completa de la IA (Asistente de IA, 2026) está en el Anexo A. Hash SHA-256: `{SEAL}`. '
    'Este es el fragmento del componente que propuso:'
)
w.code(
    'Respuesta de la IA, fragmento del componente (literal)',
    "const search$ = useRef(new Subject<string>()).current;\n\n"
    "useEffect(() => {\n  const sub = search$\n    .pipe(\n      debounceTime(300),\n      map((term) => term.trim().toUpperCase()),\n"
    "      startWith(''),\n      distinctUntilChanged(),\n      switchMap((term) => packageService.searchByTrackingCode(term)),\n"
    "    )\n    .subscribe(setResults);\n  return () => sub.unsubscribe();\n}, [search$]);",
    'TSX',
)
w.table(
    ['Punto del enunciado', 'Veredicto', 'Evidencia'],
    [
        ['¿Fugas por suscripciones no canceladas?', '**No.** La limpieza de `useEffect` llama a `unsubscribe()`, equivalente a `takeUntilDestroyed`.', '`return () => sub.unsubscribe();`'],
        ['¿Usa `any` o rompe el tipado estricto?', '**No.** Tipa `Subject<string>`, `Observable<readonly WarehousePackage[]>` y el estado.', 'Compila con `strict: true`'],
        ['¿Se resolvería mejor con primitivas nativas?', '**Sí.** Es un filtro síncrono en memoria; basta con `useMemo` + `useDeferredValue`.', 'Toda la cadena `Subject → pipe → subscribe`'],
    ],
    [4.2, 7.6, 4.2],
    caption='Comprobación de los tres puntos que pide el enunciado.',
    size=8.5,
)
w.table(
    ['Defecto real', 'Consecuencia', 'Corrección'],
    [
        ['Doble fuente de verdad: `#packages` + `BehaviorSubject` sincronizados a mano', 'Si un método futuro olvida `next()`, la lista y la app divergen', 'Única fuente con `useSyncExternalStore`'],
        ['Estado copiado en `useState` (`results`)', 'Tres copias del mismo dato', 'Derivar con `useMemo`'],
        ['`switchMap` sin asincronía real', 'Suscripción interna creada y destruida en cada búsqueda', 'Cálculo síncrono'],
        ['`debounceTime(300)` fijo', 'La lista va 300 ms por detrás del texto escrito', '`useDeferredValue`, sin retardo fijo'],
        ['`new Subject()` en cada render', 'Objetos basura en cada pulsación', 'Eliminar el `Subject`'],
        ['Normalización repetida y prioridad fuera de la cadena', 'Dos mecanismos reactivos para un filtro', 'Función pura `filterPackages`'],
        ['Dependencia nueva `rxjs`', 'Más peso en el bundle', 'Ninguna dependencia nueva'],
    ],
    [5.6, 5.4, 5.0],
    caption='Defectos detectados en la respuesta de la IA (detalle en `evidence/tarea5/analisis-critico.md`).',
    size=8.5,
)
w.p(
    '**Auditoría medida, no supuesta.** Para no afirmar nada sin pruebas, el patrón literal de la IA se reprodujo en '
    'un banco de pruebas (`src/tarea5/ia-rxjs-auditoria.test.tsx`) que cuenta las suscripciones vivas del '
    '`BehaviorSubject` (`observed`) y controla el tiempo con temporizadores simulados. Resultados reales '
    '(`evidence/tarea5/auditoria-medida.log`):'
)
w.table(
    ['Experimento', 'Resultado medido'],
    [
        ['Patrón de la IA, desmontar el componente', '`observed = false`: no queda ninguna suscripción viva (la IA limpia bien)'],
        ['Mismo patrón sin `return () => sub.unsubscribe()`', '`observed = true` tras desmontar: **fuga de memoria** demostrada'],
        ['Escribir «C3D4» en el patrón de la IA', 'Durante 300 ms la lista sigue mostrando los 9 paquetes; sólo después muestra 1'],
        ['Versión final con «C3D4»', 'Resultado correcto al instante, sin temporizadores ni suscripciones'],
        ['Módulos de producción que importan `rxjs`', 'Ninguno: `rxjs` sólo existe como dependencia de desarrollo del banco de pruebas'],
    ],
    [6.0, 10.0],
    caption='Mediciones del banco de pruebas de la Tarea 5 (5 tests, todos superados).',
    size=8.5,
)
w.code_file('Prueba de fuga de memoria y de desfase temporal', 'src/tarea5/ia-rxjs-auditoria.test.tsx', 52, 74)
w.p('**Análisis crítico del alumno**')
w.quote(
    'Al revisar la respuesta de la IA comprobé primero lo que pedía el enunciado. La IA sí cancela la suscripción en '
    'el return del useEffect, así que no hay una fuga de memoria clásica, y tampoco usa any. Aun así, el diseño no me '
    'convence. Para filtrar nueve paquetes en memoria monta un Subject, cuatro operadores, un BehaviorSubject en el '
    'servicio y un useState que copia los datos. Tengo el mismo estado en tres sitios y tengo que acordarme de '
    'sincronizarlos a mano. Además, switchMap no aporta nada porque no hay ninguna petición que cancelar, y '
    'debounceTime(300) hace que la lista vaya siempre 300 ms por detrás de lo que escribe el operario. Mi versión usa '
    'lo que React ya trae. useSyncExternalStore lee una única fuente de verdad, useMemo deriva la lista sólo cuando '
    'cambia algo y useDeferredValue evita bloquear el teclado sin un retardo fijo. No hay suscripciones manuales que '
    'limpiar, de modo que no puede haber fugas aunque alguien olvide un unsubscribe. Si mañana la búsqueda fuera '
    'contra una API, ahí sí usaría switchMap para cancelar peticiones antiguas. — Guillermo Torres'
)
w.code_file('Versión final integrada: filtrado sin suscripciones', 'src/hooks/usePackageFilter.ts', 1, 51)
w.code(
    'Diff de integración en la página (`evidence/tarea5/diff-final.md`, extracto)',
    "-  const visible = useMemo(() => {\n-    const term = query.trim().toUpperCase();\n-    return packages.filter(\n"
    "-      (p) => (priority === 'ALL' || p.priority === priority) && p.trackingCode.includes(term),\n-    );\n"
    "-  }, [packages, priority, query]);\n"
    "+  // Tarea 5: filtrado reactivo sin suscripciones manuales (ver hooks/usePackageFilter.ts).\n"
    "+  const { visible, isStale } = usePackageFilter(packages, query, priority);\n"
    "-            onIonChange={(e) => setPriority(e.detail.value as PriorityFilter)}\n"
    "+            onIonChange={(e) => {\n+              const value: unknown = e.detail.value;\n+              if (isPriorityFilter(value)) setPriority(value);\n+            }}",
    'Diff',
)
w.table(
    ['Aspecto', 'Respuesta de la IA', 'Versión final'],
    [
        ['Fuentes del estado', '3', '1'],
        ['Suscripciones manuales', '1 externa + 1 interna por búsqueda', '0'],
        ['Primitivas', 'Subject, 5 operadores, useEffect, useState', 'useDeferredValue, useMemo'],
        ['Retardo de la lista', '300 ms fijos', 'Ninguno fijo'],
        ['Dependencias nuevas', 'rxjs', 'Ninguna'],
        ['Tests', '—', '5 del filtro + 5 de auditoría (21 en total, todos OK)'],
    ],
    [4.0, 6.0, 6.0],
    caption='Comparativa técnica: por qué la versión final es superior y segura en memoria.',
)

# ---- DevOps
w.h3('4.3.6 Despliegue local con Docker + AWS emulado (LocalStack) y CI/CD')
w.p(
    'La imagen se construye en tres etapas. `build` compila con Node 24 LTS. `s3-deploy` sube el build a S3 con '
    'aws-cli. `runtime`, la imagen final, sirve el build con nginx. Así la imagen de producción no lleva Node, ni '
    'código fuente, ni dependencias de desarrollo.'
)
w.code_file('Dockerfile multi-stage', 'Dockerfile', 9, 26, 'Dockerfile')
w.code_file('Orquestación local con LocalStack', 'docker-compose.yml', 7, 48, 'YAML')
w.code_file('Despliegue en el S3 emulado', 'scripts/deploy-localstack.sh', 5, 29, 'Shell')
w.figure(CAP + 'devops-terminal-docker.png', 'Terminal: `docker compose up`, contenedores sanos, despliegue en S3 (15 objetos) y comprobación HTTP 200 de ambos sitios.', 15.5)
w.figures_row(
    [
        (CAP + 'devops-nginx-docker.png', 'App servida por nginx en Docker (localhost:8080).'),
        (CAP + 'devops-s3-localstack.png', 'Misma app servida desde el bucket S3 de LocalStack.'),
    ],
    5.8,
)
w.p(
    '**Pipeline CI/CD (`.github/workflows/ci.yml`).** Se ejecuta en cada push a `main`, `develop` y `feature/**`, '
    'y en cada pull request de GitHub. Tiene cuatro trabajos: (1) _calidad_, que ejecuta `tsc --noEmit`, los tests de Vitest '
    'y el build y publica `dist/`; (2) _accesibilidad_, que lanza Lighthouse y **rompe el build si la nota baja de '
    '100**; (3) _docker_, que construye la imagen y hace un _smoke test_ del contenedor; y (4) _localstack_, que '
    'levanta LocalStack como servicio, despliega el build en S3 con credenciales ficticias y comprueba que se sirve. '
    'El pipeline se ha ejecutado en GitHub Actions al publicar el repositorio y los cuatro trabajos terminan '
    f'en verde en 1 min 26 s ({GITHUB}/actions). Cada paso se verificó antes también en local con los mismos '
    'comandos (Figuras 2 y 19 y apartado 4.3.4), y el despliegue a producción no necesita guardar ningún token '
    'en el repositorio.'
)
if (ROOT / CAP / 'ci-github-actions.png').exists():
    w.figure(CAP + 'ci-github-actions.png', 'Ejecución del pipeline CI/CD en GitHub Actions: los cuatro trabajos en verde.', 15)
w.code_file('Trabajo de despliegue en LocalStack dentro del pipeline', '.github/workflows/ci.yml', 92, 126, 'YAML')

# ---- Vercel
w.h3('4.3.7 Despliegue en Vercel')
w.p(
    f'La aplicación se desplegó en el proyecto `logitrack-express` de Vercel mediante su API. Se subieron los '
    f'archivos fuente necesarios para compilar (sin tests) y Vercel ejecutó `npm install` y `npm run build` '
    f'(`tsc` + `vite build`) en sus servidores con Node 24. El resultado se sirve desde su CDN con las '
    f'reescrituras de SPA y las cabeceras de `vercel.json`. URL de producción: **{VERCEL}**. Al conectar el '
    f'repositorio con la integración Git de Vercel, cada push a `main` publicaría en producción y cada pull '
    f'request generaría una URL de previsualización.'
)
w.code_file('Configuración de Vercel', 'vercel.json', 1, 21, 'JSON')
if (ROOT / CAP / 'vercel-produccion.png').exists():
    w.figure(CAP + 'vercel-produccion.png', f'Aplicación en producción en Vercel ({VERCEL}).', 6.5)
if (ROOT / CAP / 'vercel-lighthouse.png').exists():
    w.figure(CAP + 'vercel-lighthouse.png', 'Lighthouse sobre la URL de producción de Vercel: Performance 90, Accessibility 100, Best Practices 100, SEO 100 (`evidence/vercel/`).', 15)

# ---- Git
w.h3('4.3.8 Control de versiones')
w.p(
    'El repositorio sigue Git Flow. `main` recibe sólo versiones estables, `develop` integra el trabajo y cada '
    'tarea vive en su rama `feature/*`. El Anexo D muestra el grafo real del historial.'
)

# ------------------------------------------------------------------ 5
w.h1('5. CONCLUSIONES')
w.table(
    ['Criterio', 'Peso', 'Cumplimiento y evidencia'],
    [
        ['RA1 · CE1.c, CE1.d', '20 %', 'Capas modelo → servicio → página → componente; estado inmutable; `strict` sin `any` (4.3.1)'],
        ['RA2 · CE2.b, CE2.c', '20 %', 'Vista declarativa con componentes nativos de Ionic, binding explícito y consola limpia (4.3.2)'],
        ['RA3 · CE3.b, CE3.c', '25 %', 'Componente desacoplado con props tipadas y evento al padre; antes/después (4.3.3)'],
        ['RA4 · CE4.a, CE4.b, CE4.c', '20 %', 'Lighthouse 84 → 100, nueve mejoras WCAG justificadas y ergonomía (4.3.4)'],
        ['Uso crítico de IA', '15 %', 'Respuesta sellada, defectos reales identificados, refactor sin suscripciones y con tests (4.3.5)'],
    ],
    [4.0, 1.6, 10.4],
    caption='Cumplimiento de la rúbrica.',
)
w.p(
    'Se han cumplido los objetivos. La aplicación es rápida, accesible al 100 % según Lighthouse y fácil de '
    'mantener gracias a la separación en capas. Lo que más he aprendido es que la accesibilidad no se «añade al '
    'final»: los fallos detectados venían de decisiones de diseño tempranas (paleta, botones de solo icono, '
    'viewport). Corregirlos con un criterio WCAG concreto en la mano fue mucho más eficaz que retocar a ojo.'
)
w.p(
    'La Tarea 5 deja otra conclusión: que la IA genere código correcto no significa que sea el adecuado. La '
    'respuesta no tenía fugas ni `any`, pero era sobreingeniería para el problema. Para detectarlo hace falta '
    'entender el framework, no sólo leer el código.'
)
w.p(
    '**Límites de lo verificado:** las puntuaciones de Lighthouse se midieron en local con emulación móvil. La '
    'nota de rendimiento (81 en local, 90 en producción con compresión de Vercel) depende de la red y la CPU '
    'simuladas, por lo que puede variar ligeramente entre ejecuciones.'
)

# ------------------------------------------------------------------ 6
w.h1('6. LÍNEAS DE INVESTIGACIÓN FUTURAS')
w.bullets(
    [
        'Empaquetar la app como nativa con Capacitor (ya integrado en el proyecto) y usar el escáner de códigos de barras de la tablet para leer el `trackingCode`.',
        'Sustituir los datos simulados por una API real. En ese escenario sí tendría sentido `switchMap` para cancelar peticiones obsoletas.',
        'Añadir pruebas automáticas de accesibilidad con axe dentro de los tests de Playwright y probar con lectores de pantalla reales (TalkBack, VoiceOver).',
        'Funcionamiento sin conexión (PWA con service worker) para zonas del almacén sin cobertura.',
    ]
)

# ------------------------------------------------------------------ 7
w.h1('7. BIBLIOGRAFÍA')
w.bibliography(
    sorted(
        [
            'Asistente de IA. (2026). _Respuesta a una consulta sobre filtrado reactivo con RxJS en Ionic/React_ [Modelo de IA]. [URL de la conversación no disponible]',
            'Desarrollo de Interfaces. (2026). _Actividad 2: Construcción de interfaces híbridas reactivas y accesibles con Ionic & Angular_ [Enunciado de la actividad]. CFGS DAM, curso 2026/2027.',
            'Docker Inc. (s.f.). _Docker Compose_. https://docs.docker.com/compose/',
            'GitHub. (s.f.). _GitHub Actions documentation_. https://docs.github.com/en/actions',
            'Google. (s.f.). _Introduction to Lighthouse_. Chrome for Developers. https://developer.chrome.com/docs/lighthouse/overview',
            'Ionic. (s.f.-a). _Ionic React overview_. https://ionicframework.com/docs/react',
            'Ionic. (s.f.-b). _Item Sliding_. https://ionicframework.com/docs/api/item-sliding',
            'LocalStack. (s.f.). _LocalStack documentation_. https://docs.localstack.cloud/',
            'Meta Open Source. (s.f.-a). _useDeferredValue_. React. https://react.dev/reference/react/useDeferredValue',
            'Meta Open Source. (s.f.-b). _useMemo_. React. https://react.dev/reference/react/useMemo',
            'Meta Open Source. (s.f.-c). _useSyncExternalStore_. React. https://react.dev/reference/react/useSyncExternalStore',
            'Microsoft. (s.f.). _TSConfig reference: strict_. TypeScript. https://www.typescriptlang.org/tsconfig/#strict',
            'RxJS. (s.f.). _Operators_. https://rxjs.dev/guide/operators',
            'Vercel. (s.f.). _Project configuration (vercel.json)_. https://vercel.com/docs/project-configuration',
            'World Wide Web Consortium. (2018). _Web Content Accessibility Guidelines (WCAG) 2.1_. https://www.w3.org/TR/WCAG21/',
        ],
        key=lambda s: s.lower(),
    )
)

# ------------------------------------------------------------------ 8
w.h1('8. ANEXOS')
w.h2('Anexo A · Respuesta literal de la IA (Tarea 5)')
w.p(f'Archivo `evidence/tarea5/respuesta-ia-rxjs.md` · SHA-256 `{SEAL}` · comprobación: `sha256sum -c evidence/tarea5/SEAL.sha256` → OK.')
w.code('Respuesta de la IA (texto íntegro, sin modificar)', (ROOT / 'evidence/tarea5/respuesta-ia-rxjs.md').read_text(encoding='utf-8'), 'Markdown')
w.h2('Anexo B · Índice de evidencias del repositorio')
w.table(
    ['Carpeta / archivo', 'Contenido'],
    [
        ['`evidence/tarea1/`', 'Log de `ionic start`, `tsc --noEmit`, Vitest y build'],
        ['`evidence/tarea2/consola-playwright.json`', 'Mensajes de consola registrados durante las capturas (0 errores, 0 advertencias)'],
        ['`evidence/tarea4/lighthouse-inicial.report.{json,html}`', 'Auditoría inicial (84/100)'],
        ['`evidence/tarea4/lighthouse-final.report.{json,html}`', 'Auditoría final (100/100)'],
        ['`evidence/tarea4/wcag-table.md`', 'Tabla comparativa completa'],
        ['`evidence/tarea5/`', 'Prompt, respuesta sellada, SEAL.sha256, análisis crítico, diff final y cita APA 7'],
        ['`evidence/devops/`', 'Logs de Docker Compose, despliegue en S3 y comprobaciones HTTP'],
        ['`evidence/vercel/`', 'Informe Lighthouse de la URL de producción en Vercel'],
        ['`evidence/capturas/`', 'Todas las figuras de esta memoria'],
        ['`scripts/evidencias/`', 'Scripts que regeneran las capturas'],
    ],
    [6.5, 9.5],
)
w.h2('Anexo C · Cómo ejecutar el proyecto')
w.code(
    'Puesta en marcha',
    f'git clone {GITHUB}.git' + '\n# (o, sin conexión: git clone logitrack-express.bundle logitrack-express)'
    '\ncd logitrack-express\nnpm ci\n\n'
    '# Desarrollo\nionic serve                          # http://localhost:8100\n\n'
    '# Calidad\nnpx tsc --noEmit && npx vitest run && npm run build\n\n'
    '# Despliegue local (Docker + LocalStack)\ndocker compose up --build -d\n'
    '#   http://localhost:8080\n#   http://logitrack-express.s3-website.localhost.localstack.cloud:4566/',
    'Shell',
)
w.h2('Anexo D · Historial Git (Git Flow)')
w.code('Salida de `git log --oneline --graph`', (MEM / 'git-graph.txt').read_text(encoding='utf-8'), 'Git')

# ------------------------------------------------------------------ 9
w.h1('9. OTROS PUNTOS')
w.h2('Aportaciones personales')
w.p(
    'Más allá del enunciado, he añadido tests unitarios del servicio y del filtro, una auditoría de accesibilidad '
    'dentro del pipeline que bloquea cualquier regresión, el despliegue en un AWS emulado y scripts que regeneran '
    'todas las capturas, de modo que las evidencias se pueden reproducir.'
)
w.h2('Retos profesionales')
w.p(
    'El reto principal fue traducir un enunciado pensado para Angular a React sin perder ningún criterio evaluable. '
    'Obligó a entender qué problema resuelve cada mecanismo (Signals, `@Output`, `takeUntilDestroyed`) y no sólo su '
    'sintaxis. El segundo fue mantener el contraste AA con un tema oscuro pensado para poca luz.'
)

out = MEM / 'DI_P1_TorresGuillermo.docx'
doc.save(str(out))
print('OK', out)
