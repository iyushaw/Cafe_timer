"""
Wire protocol for EEO gRPC messages.

Serialization format:
  - All messages are JSON-encoded with a 4-byte length prefix (big-endian).
  - This is compatible with the .proto schema field numbers as JSON keys.
  - In production, replace with compiled protobuf stubs (grpcio-tools).
"""

import json
import struct

PROTO_VERSION = 1

ACTION_NAMES = {
    0: "LOCK",
    1: "UNLOCK",
    2: "REBOOT",
    3: "SHUTDOWN",
    4: "EXECUTE_SCRIPT",
    5: "UPDATE",
}


def encode_heartbeat(
    agent_id: str,
    hostname: str,
    cpu_percent: float,
    ram_percent: float,
    active_user: str = "",
    uptime_seconds: int = 0,
    timestamp: int = 0,
) -> bytes:
    msg = {
        "1": agent_id,
        "2": hostname,
        "3": cpu_percent,
        "4": ram_percent,
        "5": active_user,
        "6": uptime_seconds,
        "7": timestamp or None,
    }
    return json.dumps(msg).encode()


def decode_heartbeat(data: bytes) -> dict:
    return json.loads(data.decode())


def encode_command(
    command_id: str,
    action: int,
    payload: bytes = b"",
    signature: bytes = b"",
    signer_cert: str = "",
    issued_at: int = 0,
) -> bytes:
    msg = {
        "1": command_id,
        "2": action,
        "3": payload.hex() if payload else "",
        "4": signature.hex() if signature else "",
        "5": signer_cert,
        "6": issued_at or None,
    }
    return json.dumps(msg).encode()


def decode_command(data: bytes) -> dict:
    msg = json.loads(data.decode())
    if msg.get("3"):
        msg["3"] = bytes.fromhex(msg["3"])
    if msg.get("4"):
        msg["4"] = bytes.fromhex(msg["4"])
    return msg


def encode_ack(command_id: str, accepted: bool, error: str = "") -> bytes:
    msg = {"1": command_id, "2": accepted, "3": error}
    return json.dumps(msg).encode()


def decode_ack(data: bytes) -> dict:
    return json.loads(data.decode())


def frame_message(msg_bytes: bytes) -> bytes:
    return struct.pack("!I", len(msg_bytes)) + msg_bytes


def unframe_message(stream: bytes) -> tuple[bytes, bytes]:
    if len(stream) < 4:
        raise ValueError("Incomplete frame header")
    length = struct.unpack("!I", stream[:4])[0]
    end = 4 + length
    if len(stream) < end:
        raise ValueError("Incomplete frame payload")
    return stream[4:end], stream[end:]
