# rename-images

Batch-rename images based on their content using a local vision model
running in [Ollama](https://ollama.com) — no cloud API required.

Point it at a folder, and it will look at each image and rename it to a
short, descriptive slug based on what's in it.

## How it works

For every image in the target folder, the script sends it to a local
Ollama vision model with a prompt asking for a short filename slug
describing the image content, then renames the file accordingly.
Duplicate slugs get a numeric suffix (`-2`, `-3`, ...) so nothing gets
overwritten.

## Requirements

- Python 3.8+
- [Ollama](https://ollama.com) installed and running
- A vision-capable Ollama model, e.g.:

  ```bash
  ollama pull gemma4:12b-it-qat
  ```

  Other vision models work too (`qwen2.5vl`, `llava`, `moondream`, etc.) —
  just make sure the "vision" capability shows up in `ollama show <model>`.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python rename_images.py /path/to/folder
```

Example output:

```
Found 14 images. Let's go.

Frame 223.jpg  ->  product-detail-screen.jpg
Frame 224.jpg  ->  checkout-summary.jpg
Frame 228.jpg  ->  settings-panel.jpg
...
```

## Configuration

Open `rename_images.py` and tweak:

- `MODEL` — which Ollama model to use
- `PROMPT` — what to ask the model (defaults to a UI-screenshot-focused
  prompt; adjust for other kinds of images)
- `IMAGE_EXTS` — which file extensions to process

## Notes / limitations

- Not every Ollama vision model reliably decodes **WebP** images — some
  silently fail to receive the image and just hallucinate a caption.
  JPG and PNG work reliably. If your source images are WebP, convert
  them to JPG/PNG first, or rename before converting to WebP.
- Runs sequentially (one image at a time). For a few hundred images
  with a lightweight model this is fine; for large batches you may want
  to parallelize requests.
- No dry-run mode yet — renames happen immediately. Back up your files
  first if you're not sure about the prompt/model quality.

## License

MIT
