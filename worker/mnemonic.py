"""24-word security phrase for RAMduck worker identity (cross-device credits)."""
from __future__ import annotations

import hashlib
import secrets
from pathlib import Path

WORDLIST_PATHS = [
    Path(__file__).resolve().parent / "wordlist.txt",
]


def load_wordlist() -> list[str]:
    for p in WORDLIST_PATHS:
        if p.exists():
            words = [ln.strip().lower() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if len(words) >= 2048:
                return words[:2048]
    # emergency fallback
    return [f"word{i:04d}" for i in range(2048)]


def generate_phrase(n_words: int = 24) -> str:
    words = load_wordlist()
    chosen = [secrets.choice(words) for _ in range(n_words)]
    return " ".join(chosen)


def normalize_phrase(phrase: str) -> str:
    return " ".join(phrase.strip().lower().split())


def validate_phrase(phrase: str) -> bool:
    words = load_wordlist()
    parts = normalize_phrase(phrase).split()
    if len(parts) not in (12, 15, 18, 21, 24):
        return False
    return all(w in words for w in parts)


def phrase_to_worker_id(phrase: str) -> str:
    norm = normalize_phrase(phrase)
    if not validate_phrase(norm):
        raise ValueError("Invalid security phrase")
    digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
    return digest[:16]
