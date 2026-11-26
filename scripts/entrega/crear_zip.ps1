# Empaqueta los entregables de la Actividad 2 en Descargas.
# Uso: powershell -NoProfile -File scripts/entrega/crear_zip.ps1 -GitHub <url> -Vercel <url>
param(
  [string]$GitHub = '',
  [string]$Vercel = ''
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$name = 'DI_Actividad2_TorresGuillermo'
$stage = Join-Path $env:TEMP $name
$zip = Join-Path ([Environment]::GetFolderPath('UserProfile')) "Downloads\$name.zip"

if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

# 1. Memoria
Copy-Item (Join-Path $root 'memoria\DI_P1_TorresGuillermo.pdf') (Join-Path $stage '1_Memoria_DI_P1_TorresGuillermo.pdf')

# 2. Código completo (git archive del commit actual: sin node_modules ni ficheros ignorados)
$src = Join-Path $stage '2_Codigo_y_Deploy_local_Docker_LocalStack_CICD'
New-Item -ItemType Directory -Path $src | Out-Null
$tar = Join-Path $env:TEMP "$name-src.zip"
git -C $root archive --format=zip --prefix=logitrack-express/ -o $tar HEAD
Expand-Archive -Path $tar -DestinationPath $src -Force
Remove-Item $tar -Force
# Repositorio Git completo (todas las ramas e historial): git clone logitrack-express.bundle
git -C $root bundle create (Join-Path $src 'logitrack-express.bundle') --all

# 3. Vercel
$ver = Join-Path $stage '3_Deploy_Vercel'
New-Item -ItemType Directory -Path $ver | Out-Null
Copy-Item (Join-Path $root 'vercel.json') $ver
$cap = Join-Path $root 'evidence\capturas'
foreach ($f in 'vercel-produccion.png', 'vercel-lighthouse.png') {
  if (Test-Path (Join-Path $cap $f)) { Copy-Item (Join-Path $cap $f) $ver }
}

$leeme = @"
ACTIVIDAD 2 · DESARROLLO DE INTERFACES (0488) · 2º DAM · 2026/2027
Alumno: Guillermo Torres · Tutor: Carmelo

ENTREGABLES
1. Memoria en PDF (plantilla del centro + APA 7): 1_Memoria_DI_P1_TorresGuillermo.pdf
2. Deploy local Docker + AWS emulado (LocalStack) + CI/CD:
   2_Codigo_y_Deploy_local_Docker_LocalStack_CICD/logitrack-express/
     - Dockerfile, docker-compose.yml, docker/nginx.conf, scripts/deploy-localstack.sh
     - .github/workflows/ci.yml  (tipos, tests, build, Lighthouse=100, Docker, LocalStack)
     - evidence/  (todas las evidencias citadas en la memoria)
   Ejecutar:  npm ci ; docker compose up --build -d
     App nginx:     http://localhost:8080
     S3 LocalStack: http://logitrack-express.s3-website.localhost.localstack.cloud:4566/
3. Deploy en Vercel: $Vercel
   Configuración: 3_Deploy_Vercel/vercel.json

Repositorio Git (historial completo, Git Flow): 2_Codigo_y_Deploy_local_Docker_LocalStack_CICD/logitrack-express.bundle
   Clonar:  git clone logitrack-express.bundle logitrack-express
"@
Set-Content -Path (Join-Path $stage 'LEEME.txt') -Value $leeme -Encoding UTF8

if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip
Remove-Item $stage -Recurse -Force
Get-Item $zip | Select-Object FullName, Length
