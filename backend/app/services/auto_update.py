"""
Auto-update pipeline: pushes signed binary upgrades to all endpoints.
"""
import os
import subprocess
import tempfile
from pathlib import Path

from app.core.signing import sign_command

AGENT_SRC = Path(__file__).resolve().parents[3] / "agent"


def build_signed_update(
    version: str, signing_key_pem: str, output_path: str
) -> str:
    with tempfile.TemporaryDirectory() as build_dir:
        build_path = Path(build_dir)

        subprocess.run(
            ["cmake", "-S", str(AGENT_SRC), "-B", build_path, f"-DAGENT_VERSION={version}"],
            check=True, capture_output=True,
        )
        subprocess.run(
            ["cmake", "--build", build_path, "--target", "eeo-agent"],
            check=True, capture_output=True,
        )

        binary = build_path / "eeo-agent"
        binary_data = binary.read_bytes()

        signature = sign_command(binary_data, signing_key_pem)

        update_path = Path(output_path)
        update_path.write_bytes(
            len(binary_data).to_bytes(4, "big") + binary_data + signature
        )

    return str(update_path)
