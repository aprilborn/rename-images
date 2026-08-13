#!/usr/bin/env python3
"""
Batch-rename images using a local vision model in Ollama.

Usage:
    python rename_images.py /path/to/folder

Requirements:
    pip install requests
    ollama pull gemma4:12b-it-qat
    ollama serve
"""
import sys
import re
import subprocess
import requests
import base64
from pathlib import Path

OLLAMA_HOST = "http://localhost:11434"
OLLAMA_URL = f"{OLLAMA_HOST}/api/generate"
MODEL = "gemma4:12b-it-qat"
PROMPT = (
    "Look at this UI screenshot. Reply with ONLY a short filename slug "
    "(1-3 words, lowercase, words separated by dashes) describing what "
    "screen or component this is. No extension, no explanation, no quotes."
)

IMAGE_EXTS = {".png", ".jpg", ".jpeg"}


def get_caption(image_path: Path) -> str:
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("utf-8")

    resp = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": PROMPT,
            "images": [img_b64],
            "stream": False,
        },
        timeout=120,
    )
    resp.raise_for_status()
    text = resp.json()["response"].strip()
    return text


def stop_model() -> None:
    """Unload the model from memory so Ollama isn't left holding the VRAM."""
    try:
        subprocess.run(
            ["ollama", "stop", MODEL],
            check=True,
            capture_output=True,
            timeout=30,
        )
        print(f"\nStopped {MODEL}.")
        return
    except (OSError, subprocess.SubprocessError):
        pass

    # No ollama CLI available (or it failed) - unload via the API instead.
    try:
        requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "keep_alive": 0},
            timeout=30,
        )
        print(f"\nStopped {MODEL}.")
    except requests.RequestException as e:
        print(f"\n[WARN] Could not stop {MODEL}: {e}")


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\-\s]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text[:60] or "image"


def unique_path(folder: Path, base_name: str, ext: str) -> Path:
    candidate = folder / f"{base_name}{ext}"
    counter = 2
    while candidate.exists():
        candidate = folder / f"{base_name}-{counter}{ext}"
        counter += 1
    return candidate


def main():
    if len(sys.argv) != 2:
        print("Usage: python rename_images.py /path/to/folder")
        sys.exit(1)

    folder = Path(sys.argv[1]).expanduser().resolve()
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        sys.exit(1)

    images = sorted(
        p for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXTS
    )
    if not images:
        print("No images found.")
        return

    print(f"Found {len(images)} images. Let's go.\n")

    try:
        for img in images:
            try:
                caption = get_caption(img)
                slug = slugify(caption)
                new_path = unique_path(folder, slug, img.suffix.lower())
                img.rename(new_path)
                print(f"{img.name}  ->  {new_path.name}")
            except Exception as e:
                print(f"[ERROR] {img.name}: {e}")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        stop_model()


if __name__ == "__main__":
    main()
