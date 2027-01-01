"""Shared caption and motion-title text normalization."""
from typing import Any


def sanitize_ass_text(text: Any) -> str:
    s = str(text)
    for bad, rep in (("{", "("), ("}", ")"), ("\\", "/"), ("\r", " "), ("\n", " ")):
        s = s.replace(bad, rep)
    return s.strip()


def apply_vocabulary(word: str, vocab: dict[str, str]) -> str:
    if not vocab:
        return word
    if word in vocab:
        return vocab[word]
    low = word.lower()
    for k, v in vocab.items():
        if k.lower() == low:
            return v
    return word


def normalize_caption_word(word: str, vocab: dict[str, str]) -> str:
    """Apply creator vocabulary and keep the corrected text safe for ASS."""
    return sanitize_ass_text(apply_vocabulary(sanitize_ass_text(word), vocab))
