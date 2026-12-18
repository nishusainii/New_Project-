FROM alpine:latest

RUN apk add --no-cache \
    qemu-system-x86_64 \
    qemu-img \
    bash \
    socat \
    iproute2 \
    procps \
    tini

WORKDIR /app
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

EXPOSE 80 443 2222 5901

ENTRYPOINT ["/sbin/tini", "--", "/app/entrypoint.sh"]
