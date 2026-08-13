EEO Client Certificate
======================

Common Name: admin
Issued by:   EEO Root CA
Expires:     365 days

Files:
  admin.p12   - PKCS#12 bundle for browser import (no password)
  admin.crt   - PEM certificate
  admin.key   - PEM private key (keep secret)
  ca.crt        - CA certificate (import as trusted root)

Installation:
  1. Import admin.p12 into your browser:
     Firefox:  Settings -> Certificates -> Your Certificates -> Import
     Chrome:   Settings -> Security -> Manage Certificates -> Import
  2. Import ca.crt as a trusted Certificate Authority (Authorities tab)
  3. Restart browser and visit https://localhost
