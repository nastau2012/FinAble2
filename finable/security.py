import hashlib
import os
import hmac

def hash_password(password):
    salt=os.urandom(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),salt,180000)
    return salt.hex()+":"+digest.hex()

def verify_password(password, stored):
    try:
        salt_hex,digest_hex=stored.split(":")
        digest=hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),bytes.fromhex(salt_hex),180000)
        return hmac.compare_digest(digest.hex(),digest_hex)
    except (ValueError,TypeError):
        return False
