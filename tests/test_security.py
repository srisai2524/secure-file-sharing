from utils.encryption import encrypt_file, decrypt_file, hash_password, check_password
import os

def test_file_encryption_decryption():
    original_data = b"Confidential File Data"
    encrypted_path = encrypt_file(original_data, "test.txt")
    decrypted_data = decrypt_file(encrypted_path)

    assert original_data == decrypted_data

def test_encrypted_data_is_different():
    original_data = b"Secret"
    encrypted_path = encrypt_file(original_data, "diff.txt")

    with open(encrypted_path, "rb") as f:
        encrypted_data = f.read()

    assert encrypted_data != original_data

def test_password_hashing():
    password = "mypassword"
    hashed = hash_password(password)

    assert check_password(password, hashed)
    assert not check_password("wrongpassword", hashed)