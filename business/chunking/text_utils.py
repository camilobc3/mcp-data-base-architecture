from __future__ import annotations

import re

try:
    from nltk.tokenize import sent_tokenize as _nltk_sent_tokenize
except Exception:  # pragma: no cover - fallback determinista
    _nltk_sent_tokenize = None


_SENTENCE_FALLBACK_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ0-9\"“(])")


def split_sentences(text: str) -> list[str]:
    normalized = normalize_text(text)
    if not normalized:
        return []
    if _nltk_sent_tokenize is not None:
        try:
            sentences = _nltk_sent_tokenize(normalized, language="spanish")
        except Exception:
            sentences = _SENTENCE_FALLBACK_RE.split(normalized)
    else:
        sentences = _SENTENCE_FALLBACK_RE.split(normalized)
    return [s.strip() for s in sentences if s and s.strip()]


def normalize_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Preserva párrafos, colapsa espacios internos.
    paragraphs = [re.sub(r"[ \t]+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    paragraphs = [p for p in paragraphs if p]
    return "\n\n".join(paragraphs)
