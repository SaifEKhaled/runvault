# MinIO no longer publishes images, so build the release from source
FROM golang:1.26.12-alpine3.25 AS build
ARG MINIO_RELEASE=RELEASE.2025-10-15T17-29-55Z
RUN CGO_ENABLED=0 go install -ldflags="-s -w" github.com/minio/minio@${MINIO_RELEASE}

FROM alpine:3.25
COPY --from=build /go/bin/minio /usr/local/bin/minio
EXPOSE 9000 9001
CMD ["minio", "server", "/data", "--console-address", ":9001"]
