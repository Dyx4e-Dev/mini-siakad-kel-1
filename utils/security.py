import hashlib
import hmac
import os


def hash_password(password: str, iterations: int = 100_000) -> str:
    """Menghasilkan hash password PBKDF2-SHA256 dengan salt acak."""
    if not password:
        raise ValueError("Password tidak boleh kosong.")
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
    return f"pbkdf2_sha256${iterations}${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Memverifikasi password plaintext terhadap hash yang tersimpan di database."""
    if not password or not stored_hash:
        return False
    try:
        algorithm, iter_str, salt, hash_hex = stored_hash.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
        return hmac.compare_digest(dk.hex(), hash_hex)
    except (ValueError, TypeError):
        return False
