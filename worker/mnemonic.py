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
    return [f"word{i:04d}" for i in range(2048)]


def normalize_phrase(phrase: str) -> str:
    return " ".join((phrase or "").strip().lower().split())


def phrase_to_worker_id(phrase: str) -> str:
    norm = normalize_phrase(phrase)
    if not norm:
        raise ValueError("empty phrase")
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def generate_phrase() -> str:
    words = load_wordlist()
    picks = [words[secrets.randbelow(len(words))] for _ in range(24)]
    return " ".join(picks)


def validate_phrase(phrase: str) -> tuple[bool, str]:
    words = load_wordlist()
    wordset = set(words)
    parts = normalize_phrase(phrase).split()
    if len(parts) != 24:
        return False, f"Need exactly 24 words (got {len(parts)})"
    bad = [w for w in parts if w not in wordset]
    if bad:
        return False, f"Unknown words: {', '.join(bad[:5])}"
    return True, ""
