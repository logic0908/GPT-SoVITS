from __future__ import annotations

import hashlib
from pathlib import Path

from backend.style_adapter import StyleAdapter


style_adapter = StyleAdapter()


def separate_vocals(source: Path, target: Path) -> Path:
    """Stub vocal separation.

    If Demucs is installed, this is the place to call it. For now we simply
    copy the input to the output path to keep the pipeline runnable.
    """
    if not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    return target


def convert_with_style(
    vocals_path: Path,
    prompt: str,
    strength: float,
    output_dir: Path,
) -> Path:
    """Stub style conversion using a prompt-derived fingerprint.

    This method demonstrates where the So-VITS-SVC inference would happen.
    We generate a deterministic filename based on the prompt and strength.
    """
    embedding = style_adapter.encode_prompt(prompt)
    signature = hashlib.sha1(f"{embedding}-{strength}".encode("utf-8")).hexdigest()[:10]
    output_path = output_dir / f"converted_{vocals_path.stem}_{signature}.wav"
    output_path.write_bytes(vocals_path.read_bytes())
    return output_path
