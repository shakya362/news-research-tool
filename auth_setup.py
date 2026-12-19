"""Generate a secure PBKDF2 password hash for the .env file."""
import getpass
import hashlib
import secrets

password = getpass.getpass("Choose an app password: ")
confirm = getpass.getpass("Confirm password: ")
if not password or password != confirm:
    raise SystemExit("Passwords are empty or do not match.")
salt = secrets.token_bytes(16)
digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
print("\nAdd these lines to your .env file:")
print("AUTH_USERNAME=choose_a_username")
print(f"AUTH_PASSWORD_HASH={salt.hex()}${digest.hex()}")
