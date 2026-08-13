from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def sign_command(payload: bytes, private_key_pem: str) -> bytes:
    private_key = serialization.load_pem_private_key(
        private_key_pem.encode(), password=None
    )
    if not isinstance(private_key, rsa.RSAPrivateKey):
        raise TypeError("Private key must be RSA")
    signature = private_key.sign(payload, padding.PKCS1v15(), hashes.SHA256())
    return signature


def verify_command_signature(
    payload: bytes, signature: bytes, public_key_pem: str
) -> bool:
    try:
        public_key = serialization.load_pem_public_key(public_key_pem.encode())
        if not isinstance(public_key, rsa.RSAPublicKey):
            return False
        public_key.verify(signature, payload, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False
