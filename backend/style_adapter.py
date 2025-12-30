from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass
class StyleAdapter:
    """Lightweight prompt encoder placeholder.

    Replace with Sentence-BERT + adapter conditioning for production.
    """

    def encode_prompt(self, prompt: str) -> str:
        normalized = prompt.strip().lower()
        if not normalized:
            normalized = "neutral"
        return hashlib.md5(normalized.encode("utf-8")).hexdigest()
