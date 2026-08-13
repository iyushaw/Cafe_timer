#!/usr/bin/env bash
set -euo pipefail

CA_DIR="/etc/nginx/ssl"

# Generate CA + server certs at runtime if they don't exist
if [ ! -f "$CA_DIR/ca.key" ]; then
    /usr/local/bin/setup-ca.sh
fi

# Start the internal cert-generation API (CA key stays inside this container)
python3 /usr/local/bin/cert-server.py &

exec nginx -g "daemon off;"
