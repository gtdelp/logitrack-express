# syntax=docker/dockerfile:1
# ---------------------------------------------------------------------------
# LogiTrack Express · imagen multi-stage
#   build      -> compila la app (tsc + vite) con Node LTS
#   s3-deploy  -> sube el build a un bucket S3 emulado por LocalStack
#   runtime    -> sirve el build con nginx (imagen final, la que se publica)
# ---------------------------------------------------------------------------

FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN npm run build

FROM amazon/aws-cli:2.27.0 AS s3-deploy
COPY --from=build /app/dist /site
COPY scripts/deploy-localstack.sh /usr/local/bin/deploy-localstack.sh
RUN chmod +x /usr/local/bin/deploy-localstack.sh
ENTRYPOINT ["/usr/local/bin/deploy-localstack.sh"]

FROM nginx:1.29-alpine AS runtime
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD wget -qO- http://127.0.0.1/healthz || exit 1
