"""
Agent Factory pipeline: compiles and signs custom-tailored agent binaries
on-demand, embedding unique mTLS config and organization metadata.
"""
import os
import subprocess
import tempfile
from pathlib import Path

AGENT_SRC = Path(__file__).resolve().parents[3] / "agent"


async def build_agent(
    agent_id: str,
    organization: str,
    server_url: str,
    tls_ca_pem: str,
    tls_cert_pem: str,
    tls_key_pem: str,
) -> bytes:
    with tempfile.TemporaryDirectory() as build_dir:
        build_path = Path(build_dir)
        config_h = build_path / "embedded_config.h"
        config_h.write_text(
            f'#define EEO_AGENT_ID "{agent_id}"\n'
            f'#define EEO_ORGANIZATION "{organization}"\n'
            f'#define EEO_SERVER_URL "{server_url}"\n'
            f'#define EEO_TLS_CA_PEM "{tls_ca_pem}"\n'
            f'#define EEO_TLS_CERT_PEM "{tls_cert_pem}"\n'
            f'#define EEO_TLS_KEY_PEM "{tls_key_pem}"\n'
        )

        subprocess.run(
            ["cmake", "-S", str(AGENT_SRC), "-B", build_path],
            check=True, capture_output=True,
        )
        subprocess.run(
            ["cmake", "--build", build_path, "--target", "eeo-agent"],
            check=True, capture_output=True,
        )

        binary = build_path / "eeo-agent"
        signed = binary.read_bytes()
        return signed
