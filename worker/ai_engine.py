#!/usr/bin/env python3
"""
RAMduck AI Engine v0.9.9
FLAN-T5 via AutoModelForSeq2SeqLM (works with new transformers that
removed the text2text-generation pipeline task).
"""

from __future__ import annotations

import hashlib
import json
import platform
import re
from datetime import datetime
from typing import Callable, Optional

VERSION = "0.9.9"

_model = None
_tokenizer = None
_loaded_model_id = None
_device = None

MODEL_TIERS = [
    (35, "google/flan-t5-small"),
    (70, "google/flan-t5-base"),
    (100, "google/flan-t5-large"),
]


def pick_model(power_pct: int) -> str:
    power_pct = max(10, min(100, int(power_pct)))
    for limit, model_id in MODEL_TIERS:
        if power_pct <= limit:
            return model_id
    return MODEL_TIERS[-1][1]


def check_ai_available():
    try:
        import transformers  # noqa: F401
        import torch  # noqa: F401
        return True, "AI ready"
    except ImportError:
        return False, "Install: pip install torch transformers sentencepiece"


def _pick_device():
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
    except Exception:
        pass
    return "cpu"


def load_model(model_id: str, progress: Optional[Callable[[str], None]] = None):
    """Load FLAN-T5 directly (no pipeline task name — version-proof)."""
    global _model, _tokenizer, _loaded_model_id, _device

    if _model is not None and _loaded_model_id == model_id:
        return _model, _tokenizer

    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    if progress:
        progress(f"Loading {model_id} (first time downloads weights)…")

    _device = _pick_device()
    _tokenizer = AutoTokenizer.from_pretrained(model_id)
    _model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
    _model.to(_device)
    _model.eval()
    _loaded_model_id = model_id

    if progress:
        progress(f"Ready on {_device}: {model_id}")
    return _model, _tokenizer


def build_prompts(raw: str) -> list:
    text = re.sub(r"^\[TRAIN\]\s*", "", (raw or "").strip(), flags=re.I).strip()
    if not text:
        text = "Hello"
    return [
        f"Answer like a helpful assistant in 2-4 complete sentences.\n\nUser: {text}\nAssistant:",
        f"You are ChatDuck, a friendly AI. Reply helpfully.\n\nMessage: {text}",
        f"Q: {text}\nA:",
        f"Respond helpfully to this message: {text}",
    ]


def _is_bad(answer: str, user: str) -> bool:
    a = re.sub(r"\s+", " ", (answer or "").strip().lower())
    u = re.sub(r"\s+", " ", (user or "").strip().lower())
    if not a or len(a) < 8:
        return True
    if a == u:
        return True
    if u and (a in u or u in a) and len(a) < max(20, len(u) + 5):
        return True
    if a in {"hello", "hi", "hey", "how r u", "how are you", "sup", "yo"}:
        return True
    return False


def _fallback_answer(user: str) -> str:
    u = (user or "").strip().lower()
    if any(g in u for g in ("hello", "hi", "hey", "how r u", "how are you", "what's up", "whats up")):
        return (
            "Hello! I'm ChatDuck, powered by the RAMduck worker network. "
            "Ask me about science, tech, history, or everyday topics and I'll answer clearly."
        )
    return (
        "I received your message but could not form a strong model answer just now. "
        "Try a clearer question, for example: \"What is gravity?\" or \"Explain how Wi-Fi works.\""
    )


def max_tokens_for_power(power_pct: int) -> int:
    return int(64 + (power_pct / 100.0) * 192)


def _generate(model, tokenizer, instruction: str, max_new: int) -> str:
    import torch
    inputs = tokenizer(instruction, return_tensors="pt", truncation=True, max_length=512)
    inputs = {k: v.to(_device) for k, v in inputs.items()}
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=max_new, do_sample=True, temperature=0.8, top_p=0.92)
    return tokenizer.decode(out[0], skip_special_tokens=True).strip()


def run_ai_job(prompt: str, progress: Optional[Callable[[str], None]] = None, power_pct: int = 50, machine_info: str = "") -> dict:
    ok, msg = check_ai_available()
    if not ok:
        raise RuntimeError(msg)
    model_id = pick_model(power_pct)
    model, tokenizer = load_model(model_id, progress=progress)
    max_new = max_tokens_for_power(power_pct)
    user_text = re.sub(r"^\[TRAIN\]\s*", "", (prompt or "").strip(), flags=re.I)
    if progress:
        progress(f"Generating with {model_id.split('/')[-1]} @ {power_pct}%…")
    best = ""
    used_instruction = ""
    last_err = None
    for instruction in build_prompts(user_text):
        try:
            gen = _generate(model, tokenizer, instruction, max_new)
        except Exception as e:
            last_err = e
            continue
        if not _is_bad(gen, user_text):
            best = gen
            used_instruction = instruction
            break
        if len(gen) > len(best) and gen.lower() != user_text.lower():
            best = gen
            used_instruction = instruction
    if _is_bad(best, user_text):
        if last_err and not best:
            raise RuntimeError(str(last_err))
        best = _fallback_answer(user_text)
        used_instruction = "(local fallback)"
    result = {
        "prompt": prompt,
        "instruction": used_instruction,
        "generated_text": best,
        "text": best,
        "answer": best,
        "model": model_id,
        "power_pct": power_pct,
        "max_new_tokens": max_new,
        "timestamp": datetime.now().isoformat(),
        "version": VERSION,
        "machine": machine_info or platform.platform(),
    }
    result["result_hash"] = hashlib.sha256(
        json.dumps({"prompt": result["prompt"], "generated_text": result["generated_text"], "model": result["model"], "timestamp": result["timestamp"]}, sort_keys=True).encode()
    ).hexdigest()[:24]
    return result


def run_train_step(example: dict, progress: Optional[Callable[[str], None]] = None, power_pct: int = 50) -> dict:
    src = example.get("input") or example.get("prompt") or ""
    target = example.get("target") or example.get("label") or ""
    if progress:
        progress("Training micro-batch…")
    out = run_ai_job(src, progress=progress, power_pct=power_pct)
    return {
        "type": "train",
        "input": src,
        "provided_target": target,
        "worker_output": out.get("answer") or out.get("text"),
        "model": out.get("model"),
        "power_pct": power_pct,
        "timestamp": datetime.now().isoformat(),
        "result_hash": out.get("result_hash"),
    }
