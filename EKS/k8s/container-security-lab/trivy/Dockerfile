# syntax=docker/dockerfile:1
# 6주차 테스트용 nginx: 기준 이미지를 digest로 고정하고 OS 패키지를 최신 패치로 올린 뒤 비root로 실행
FROM nginxinc/nginx-unprivileged:1.29-alpine@sha256:0c79d56aee561a1d81c63f00eee5fb5fe29279560cdc55e91425133104c7fbe6
USER root
RUN apk upgrade --no-cache
USER 101
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
LABEL org.opencontainers.image.title="cs9-week6-nginx-hardened" \
      org.opencontainers.image.description="Cloud Security 9기 6주차 PSA·Falco·Trivy 실습용 nginx" \
      org.opencontainers.image.base.name="docker.io/nginxinc/nginx-unprivileged:1.29-alpine"
