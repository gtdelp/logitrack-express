#!/bin/sh
# Despliega el build estático en un bucket S3 de LocalStack (emulador de AWS).
# Credenciales de prueba: LocalStack acepta cualquier valor; nunca se usan claves reales.
set -eu

ENDPOINT="${AWS_ENDPOINT_URL:-http://localstack:4566}"
BUCKET="${BUCKET_NAME:-logitrack-express}"
AWS="aws --endpoint-url=$ENDPOINT --region ${AWS_DEFAULT_REGION:-eu-south-2}"

echo ">> Esperando a LocalStack en $ENDPOINT"
i=0
until $AWS s3 ls >/dev/null 2>&1; do
  i=$((i + 1)); [ "$i" -gt 30 ] && { echo "LocalStack no responde"; exit 1; }
  sleep 2
done

echo ">> Creando bucket s3://$BUCKET"
$AWS s3 mb "s3://$BUCKET" 2>/dev/null || echo "   (ya existía)"

echo ">> Configurando alojamiento web estático (SPA: error -> index.html)"
$AWS s3 website "s3://$BUCKET" --index-document index.html --error-document index.html

echo ">> Sincronizando /site -> s3://$BUCKET"
$AWS s3 sync /site "s3://$BUCKET" --delete --only-show-errors

echo ">> Objetos publicados:"
$AWS s3 ls "s3://$BUCKET" --recursive --human-readable --summarize | tail -3

echo ">> Sitio disponible en: http://$BUCKET.s3-website.localhost.localstack.cloud:4566/"
