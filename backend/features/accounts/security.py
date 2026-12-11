"""Pockets a, b, h: hashing, tokens, recovery codes. PINs and codes are only ever kept as salted bcrypt hashes;
session tokens are random and kept as sha256 hashes (a stolen DB copy can't sign anyone in)."""
import hashlib
import re
import secrets

import bcrypt

ROUNDS = 10
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no I, O, 0, 1
_DUMMY = bcrypt.hashpw(b"0000", bcrypt.gensalt(ROUNDS))

PHONE = re.compile(r"^[6-9][0-9]{9}$")
PIN = re.compile(r"^[0-9]{4}$")
NAME = re.compile(r"^[A-Za-z][A-Za-z .'-]{0,28}[A-Za-z.]$")


def clean_phone(raw: str) -> str:
    digits = re.sub(r"[\s()-]", "", raw or "")
    if digits.startswith("+91") and len(digits) == 13:
        digits = digits[3:]
    return digits


def valid_name(name: str) -> bool:
    name = (name or "").strip()
    return bool(NAME.match(name)) and 2 <= sum(c.isalpha() for c in name) and len(name) <= 30


def hash_secret(value: str) -> str:
    return bcrypt.hashpw(value.encode(), bcrypt.gensalt(ROUNDS)).decode()


def check_secret(value: str, hashed: str | None) -> bool:
    if not hashed:
        bcrypt.checkpw(b"x", _DUMMY)  # same cost whether or not the account exists
        return False
    return bcrypt.checkpw(value.encode(), hashed.encode())


def new_code() -> str:
    raw = "".join(secrets.choice(CODE_ALPHABET) for _ in range(8))
    return f"{raw[:4]}-{raw[4:]}"


def norm_code(code: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (code or "").upper())


def new_token() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    return token, token_hash(token)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def mask_phone(phone: str) -> str:
    return f"{phone[:2]}•••••{phone[-3:]}"
