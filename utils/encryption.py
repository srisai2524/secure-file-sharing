import os
import bcrypt
from cryptography.fernet import Fernet

# -------------------------------
# KEY MANAGEMENT
# -------------------------------

KEY_FILE = "secret.key"
UPLOAD_FOLDER = "uploads"

def generate_key():
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as key_file:
        key_file.write(key)

def load_key():
    if not os.path.exists(KEY_FILE):
        generate_key()
    return open(KEY_FILE, "rb").read()

def get_cipher():
    key = load_key()
    return Fernet(key)

# -------------------------------
# FILE ENCRYPTION
# -------------------------------

def encrypt_file(file_bytes, filename):
    cipher = get_cipher()

    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    encrypted_data = cipher.encrypt(file_bytes)
    encrypted_filename = filename + ".enc"
    encrypted_path = os.path.join(UPLOAD_FOLDER, encrypted_filename)

    with open(encrypted_path, "wb") as file:
        file.write(encrypted_data)

    return encrypted_path

def decrypt_file(file_path):
    cipher = get_cipher()

    with open(file_path, "rb") as file:
        encrypted_data = file.read()

    decrypted_data = cipher.decrypt(encrypted_data)
    return decrypted_data

# -------------------------------
# PASSWORD SECURITY
# -------------------------------

def hash_password(password):
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed

def check_password(password, hashed_password):
    return bcrypt.checkpw(password.encode(), hashed_password)