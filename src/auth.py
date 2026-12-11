"""Sign-up and login. Passwords are never stored: only a salted PBKDF2 hash."""
import hashlib
import hmac
import re
import secrets

from src import storage

ITERATIONS = 200_000


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS).hex()


def sign_up(username, display_name, stream, password, college=None):
    """Returns (ok, message)."""
    username = username.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
        return False, "Username must be 3-20 characters: letters, numbers or _ only."
    if not display_name.strip():
        return False, "Please enter your name."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if storage.get_user(username):
        return False, "That username is taken. Try another one."
    salt = secrets.token_hex(16)
    storage.create_user(username, display_name.strip(), stream, salt, _hash(password, salt),
                        (college or "").strip() or None)
    return True, "Account created!"


def login(username, password):
    """Returns the user dict if the password is right, else None."""
    user = storage.get_user(username.strip().lower())
    if user and hmac.compare_digest(user["pw_hash"], _hash(password, user["salt"])):
        return user
    return None
