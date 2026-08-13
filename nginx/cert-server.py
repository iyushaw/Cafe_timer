#!/usr/bin/env python3
"""
Minimal HTTP server that generates client certificates by calling
issue-client-cert.sh.  Runs inside the nginx container so the CA key
never leaves this container.
"""

import http.server
import json
import os
import subprocess
import sys
import tempfile

CERT_SCRIPT = "/usr/local/bin/issue-client-cert.sh"
PORT = int(os.environ.get("CERT_SERVER_PORT", "8443"))


class CertHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b""
        try:
            data = json.loads(body)
            cn = data.get("common_name", "").strip()
        except (json.JSONDecodeError, ValueError):
            self._respond(400, b'{"error":"invalid json"}')
            return

        if not cn:
            self._respond(400, b'{"error":"common_name required"}')
            return

        try:
            with tempfile.TemporaryDirectory() as tmp:
                result = subprocess.run(
                    [CERT_SCRIPT, cn, tmp],
                    capture_output=True, text=True, timeout=30,
                )
                if result.returncode != 0:
                    self._respond(500, json.dumps({
                        "error": result.stderr or "cert script failed"
                    }).encode())
                    return

                p12_path = os.path.join(tmp, f"{cn}.p12")
                if not os.path.exists(p12_path):
                    self._respond(500, b'{"error":"p12 not generated"}')
                    return

                with open(p12_path, "rb") as f:
                    data = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "application/x-pkcs12")
            self.send_header("Content-Disposition",
                             f'attachment; filename="{cn}.p12"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except subprocess.TimeoutExpired:
            self._respond(504, b'{"error":"cert generation timed out"}')
        except Exception as e:
            self._respond(500, json.dumps({"error": str(e)}).encode())

    def _respond(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[cert-server] {fmt % args}\n")


if __name__ == "__main__":
    server = http.server.HTTPServer(("0.0.0.0", PORT), CertHandler)
    sys.stderr.write(f"[cert-server] listening on :{PORT}\n")
    server.serve_forever()
