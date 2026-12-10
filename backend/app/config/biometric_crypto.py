"""AES-256-GCM encryption/decryption for biometric face templates (at-rest protection)."""

from __future__ import annotations

import base64
import hashlib
import os
import struct

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config.settings import settings


def _derive_aes256_key(raw_key: str) -> bytes:
    """Derive a 32-byte AES-256 key from base64url/hex or passphrase material."""
    stripped = raw_key.strip()
    try:
        decoded = base64.urlsafe_b64decode(stripped + "=" * (-len(stripped) % 4))
        if len(decoded) == 32:
            return decoded
    except (ValueError, TypeError):
        pass
    return hashlib.sha256(stripped.encode("utf-8")).digest()


def _resolve_key(key_id: str | None = None) -> tuple[str, bytes]:
    active_id = key_id or settings.face_template_key_id
    # Future key rotation: look up historical keys by key_id from KMS / env map
    return active_id, _derive_aes256_key(settings.face_template_key)


def pack_embedding(embedding: list[float]) -> bytes:
    """Pack float32 vector deterministically in little-endian IEEE 754 format."""
    return struct.pack(f"<{len(embedding)}f", *embedding)


def unpack_embedding(blob: bytes, expected_dim: int) -> list[float]:
    """Unpack little-endian float32 vector and verify expected dimension."""
    if len(blob) != expected_dim * 4:
        raise ValueError(f"Invalid template byte length: {len(blob)} != {expected_dim * 4}")
    return list(struct.unpack(f"<{expected_dim}f", blob))


def encrypt_embedding(
    embedding: list[float],
    aad: bytes,
    key_id: str | None = None,
) -> tuple[bytes, bytes, str]:
    """Encrypt a float32 embedding using AES-256-GCM bound to AAD (user_id + enrollment_id).

    Returns (ciphertext_with_tag, nonce_12bytes, key_id).
    """
    resolved_key_id, key_bytes = _resolve_key(key_id)
    nonce = os.urandom(12)
    plaintext = pack_embedding(embedding)
    ciphertext = AESGCM(key_bytes).encrypt(nonce, plaintext, aad)
    return ciphertext, nonce, resolved_key_id


def decrypt_embedding(
    ciphertext: bytes,
    nonce: bytes,
    expected_dim: int,
    aad: bytes,
    key_id: str,
) -> list[float]:
    """Decrypt and authenticate an AES-256-GCM face template."""
    _, key_bytes = _resolve_key(key_id)
    try:
        plaintext = AESGCM(key_bytes).decrypt(nonce, ciphertext, aad)
    except InvalidTag as exc:
        raise ValueError("FACE_TEMPLATE_INTEGRITY_ERROR") from exc
    return unpack_embedding(plaintext, expected_dim)
