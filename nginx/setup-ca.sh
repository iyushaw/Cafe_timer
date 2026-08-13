#!/usr/bin/env bash
set -euo pipefail

CA_DIR="/etc/nginx/ssl"
mkdir -p "$CA_DIR"

# CA key and cert
if [ ! -f "$CA_DIR/ca.key" ]; then
  openssl genrsa -out "$CA_DIR/ca.key" 4096
  openssl req -x509 -new -nodes -key "$CA_DIR/ca.key" \
    -sha256 -days 3650 \
    -subj "/C=XX/ST=State/L=City/O=EEO/CN=EEO Root CA" \
    -out "$CA_DIR/ca.crt"
fi

# Server key and cert signed by CA
if [ ! -f "$CA_DIR/server.key" ]; then
  openssl genrsa -out "$CA_DIR/server.key" 2048
  openssl req -new -key "$CA_DIR/server.key" \
    -subj "/C=XX/ST=State/L=City/O=EEO/CN=server.eeo.local" \
    -out "$CA_DIR/server.csr"
  openssl x509 -req -in "$CA_DIR/server.csr" \
    -CA "$CA_DIR/ca.crt" -CAkey "$CA_DIR/ca.key" -CAcreateserial \
    -out "$CA_DIR/server.crt" -days 365 -sha256
  rm "$CA_DIR/server.csr"
fi

echo "CA and server certificates ready at $CA_DIR"
