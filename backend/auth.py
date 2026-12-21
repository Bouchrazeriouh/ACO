import hashlib
import json
import os
import secrets
from pathlib import Path
from typing import Dict, Optional, Tuple

USERS_FILE = Path(__file__).resolve().parent.parent / "data" / "users.json"


def _ensure_store() -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        # Compte de démonstration prêt à l'emploi
        default_users = {
            "etudiant@demo.ma": {
                "full_name": "Salma Benali",
                "password_hash": _hash_password("python123"),
                "profile": {
                    "level": "Débutant",
                    "available_hours": 5.0,
                    "objective": "Apprendre les bases",
                    "mastered_ids": [],
                },
            }
        }
        USERS_FILE.write_text(json.dumps(default_users, ensure_ascii=False, indent=2), encoding="utf-8")


def _hash_password(password: str, salt: Optional[str] = None) -> str:
    if salt is None:
        salt = secrets.token_hex(8)
    digest = hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    check = hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()
    return secrets.compare_digest(check, digest)


def _load_users() -> Dict[str, dict]:
    _ensure_store()
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def _save_users(users: Dict[str, dict]) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")


def register_user(email: str, full_name: str, password: str) -> Tuple[bool, str]:
    email_key = email.strip().lower()
    if not email_key or "@" not in email_key:
        return False, "Veuillez saisir une adresse email valide."
    if len(full_name.strip()) < 2:
        return False, "Veuillez saisir votre nom complet."
    if len(password) < 4:
        return False, "Le mot de passe doit contenir au moins 4 caractères."

    users = _load_users()
    if email_key in users:
        return False, "Un compte existe déjà avec cet email."

    users[email_key] = {
        "full_name": full_name.strip(),
        "password_hash": _hash_password(password),
        "profile": {
            "level": "Débutant",
            "available_hours": 5.0,
            "objective": "Apprendre les bases",
            "mastered_ids": [],
        },
    }
    _save_users(users)
    return True, "Compte créé avec succès. Vous pouvez vous connecter."


def authenticate_user(email: str, password: str) -> Tuple[bool, Optional[dict], str]:
    email_key = email.strip().lower()
    users = _load_users()
    user = users.get(email_key)
    if not user or not _verify_password(password, user["password_hash"]):
        return False, None, "Email ou mot de passe incorrect."
    return True, {"email": email_key, **user}, "Connexion réussie."


def update_user_profile(email: str, full_name: str, profile_data: dict) -> None:
    email_key = email.strip().lower()
    users = _load_users()
    if email_key in users:
        users[email_key]["full_name"] = full_name.strip() or users[email_key]["full_name"]
        users[email_key]["profile"] = profile_data
        _save_users(users)
