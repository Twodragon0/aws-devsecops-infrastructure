# syntax=docker/dockerfile:1
# 7주차 실습 이미지: 6주차 하드닝 nginx에 정적 페이지 한 장을 얹는다.
# 기준 이미지는 digest로 고정하고, OS 패키지를 최신 패치로 올린 뒤 비root(uid 101)로 실행한다.
FROM nginxinc/nginx-unprivileged:1.29-alpine@sha256:0c79d56aee561a1d81c63f00eee5fb5fe29279560cdc55e91425133104c7fbe6
USER root
RUN apk upgrade --no-cache
COPY index.html /usr/share/nginx/html/index.html
USER 101
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
LABEL org.opencontainers.image.title="cs9-week7-web" \
      org.opencontainers.image.description="Cloud Security 9기 7주차 로컬 공급망 실습용 nginx" \
      org.opencontainers.image.base.name="docker.io/nginxinc/nginx-unprivileged:1.29-alpine"
