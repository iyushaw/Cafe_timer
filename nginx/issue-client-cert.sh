#!/usr/bin/env bash
set -euo pipefail

CLIENT_NAME="${1:-admin}"
CA_DIR="/etc/nginx/ssl"
OUT_DIR="${2:-./client-certs}"

mkdir -p "$OUT_DIR"

openssl genrsa -out "$OUT_DIR/$CLIENT_NAME.key" 2048
openssl req -new -key "$OUT_DIR/$CLIENT_NAME.key" \
  -subj "/C=XX/ST=State/L=City/O=EEO/CN=$CLIENT_NAME" \
  -out "$OUT_DIR/$CLIENT_NAME.csr"
openssl x509 -req -in "$OUT_DIR/$CLIENT_NAME.csr" \
  -CA "$CA_DIR/ca.crt" -CAkey "$CA_DIR/ca.key" -CAcreateserial \
  -out "$OUT_DIR/$CLIENT_NAME.crt" -days 365 -sha256

# Bundle into PKCS12 for browser import
openssl pkcs12 -export \
  -in "$OUT_DIR/$CLIENT_NAME.crt" \
  -inkey "$OUT_DIR/$CLIENT_NAME.key" \
  -certfile "$CA_DIR/ca.crt" \
  -out "$OUT_DIR/$CLIENT_NAME.p12" \
  -passout pass:

rm "$OUT_DIR/$CLIENT_NAME.csr"
echo "Client certificate issued: $OUT_DIR/$CLIENT_NAME.p12"
