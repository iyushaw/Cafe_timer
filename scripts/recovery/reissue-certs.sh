#!/usr/bin/env bash
#
# Out-of-band recovery: regenerate server and admin client certificates
# Run on the Nginx host when management lockout occurs (e.g. lost certs).
#
set -euo pipefail

CA_DIR="/etc/nginx/ssl"
BACKUP_DIR="/tmp/eeo-recovery-$(date +%s)"

echo "[RECOVERY] Starting out-of-band certificate recovery..."
echo "[RECOVERY] Backing up existing CA to $BACKUP_DIR"
mkdir -p "$BACKUP_DIR"
[ -f "$CA_DIR/ca.key" ] && cp "$CA_DIR/ca.key" "$BACKUP_DIR/ca.key"
[ -f "$CA_DIR/ca.crt" ] && cp "$CA_DIR/ca.crt" "$BACKUP_DIR/ca.crt"

# Re-run CA setup (idempotent — skips if CA exists)
/usr/local/bin/setup-ca.sh

# Issue a new admin client cert
ISSUE="/usr/local/bin/issue-client-cert.sh"
if [ -f "$ISSUE" ]; then
  bash "$ISSUE" "recovery-admin" "/tmp/eeo-recovery-certs"
  echo "[RECOVERY] New admin certificate: /tmp/eeo-recovery-certs/recovery-admin.p12"
  echo "[RECOVERY] Import into your browser to regain access."
else
  echo "[RECOVERY] WARNING: issue-client-cert.sh not found — manual cert issuance required."
fi

echo "[RECOVERY] Done."
