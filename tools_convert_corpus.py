"""Convert corpus PDFs to plain text (.md) for indexing.

In : sandbox/corpus/*.pdf
Out: sandbox/corpus/*.md  (one per PDF; text layer only, per spec §15 text-only)
Run: uv run --with pymupdf python tools_convert_corpus.py

Schematics/waveforms/tables are dropped at extraction (S7 indexes text only).
"""
import sys
from pathlib import Path

import fitz  # PyMuPDF

CORPUS = Path(__file__).parent / "sandbox" / "corpus"

def main() -> None:
    pdfs = sorted(CORPUS.glob("*.pdf"))
    total_words = 0
    rows = []
    for pdf in pdfs:
        md = pdf.with_suffix(".md")
        if md.exists():
            words = len(md.read_text(encoding="utf-8").split())
            total_words += words
            rows.append((md.name, words, "exists"))
            continue
        try:
            doc = fitz.open(pdf)
            text = "\n".join(page.get_text("text") for page in doc)
            doc.close()
            md.write_text(text, encoding="utf-8")
            words = len(text.split())
            total_words += words
            rows.append((md.name, words, "ok"))
        except Exception as e:
            rows.append((pdf.name, 0, f"FAIL {type(e).__name__}: {e}"))
        print(f"{rows[-1][2]:>6}  {rows[-1][1]:>8} words  {rows[-1][0]}", flush=True)
    # ~chunks at 400-word window / 320 stride
    est_chunks = sum(max(1, (w - 80) // 320 + 1) for _, w, _ in rows if w)
    print(f"\nPDFs: {len(pdfs)} | total words: {total_words:,} | est. chunks (400/80): ~{est_chunks:,}")

if __name__ == "__main__":
    main()
