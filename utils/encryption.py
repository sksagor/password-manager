from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os

# --- Key Derivation ---
def derive_key(master_password: str, salt: bytes) -> bytes:
    """Derives a strong encryption key from the master password and salt."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,  # Higher iterations increase security but take more time
        backend=default_backend()
    )
    return base64.urlsafe_b64encode(kdf.derive(master_password.encode()))

# --- Encryption/Decryption ---
class PasswordEncryptor:
    def __init__(self, master_password: str, salt: bytes):
        self.key = derive_key(master_password, salt)
        self.fernet = Fernet(self.key)

    def encrypt_data(self, data: str) -> bytes:
        """Encrypts a string."""
        return self.fernet.encrypt(data.encode())

    def decrypt_data(self, encrypted_data: bytes) -> str:
        """Decrypts bytes into a string."""
        return self.fernet.decrypt(encrypted_data).decode()

# --- Salt Management ---
def generate_salt() -> bytes:
    """Generates a random salt."""
    return os.urandom(16)

def load_salt(filepath: str) -> bytes | None:
    """Loads salt from a file."""
    if os.path.exists(filepath):
        with open(filepath, 'rb') as f:
            return f.read()
    return None

def save_salt(salt: bytes, filepath: str):
    """Saves salt to a file."""
    with open(filepath, 'wb') as f:
        f.write(salt)

if __name__ == "__main__":
    # Example Usage:
    mp = "MySuperSecretMasterPassword"
    salt_file = "test_salt.bin"

    # Generate or load salt
    salt = load_salt(salt_file)
    if salt is None:
        salt = generate_salt()
        save_salt(salt, salt_file)
        print("Generated and saved new salt.")
    else:
        print("Loaded existing salt.")

    encryptor = PasswordEncryptor(mp, salt)

    original_text = "This is a secret password!"
    encrypted = encryptor.encrypt_data(original_text)
    decrypted = encryptor.decrypt_data(encrypted)

    print(f"Original: {original_text}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    assert original_text == decrypted