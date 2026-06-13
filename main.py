"""
main.py FINAL BOSS
─────────────────────────────────────────────
Audiobook Converter Entry Point
So remember that, u used py v3.12 to create the env

"""

import sys
import os
import time

from config import SKIP_LAST_N_PAGES, OUTPUT_DIR, VERBOSE
from extractor import extract_pages
from chunker import split_into_chapters, split_into_chunks
from synthesizer import synthesize_chunks
from exporter import export_mp3, duration_str


def main():
    # Let's make sure it's a pdf 
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    if not os.path.exists(pdf_path):
        print(f"Error: File not found — {pdf_path}")
        sys.exit(1)

    print(f"\n{'═' * 60}")
    print(f"  Audiobook Converter")
    print(f"  PDF: {pdf_path}")
    print(f"{'═' * 60}\n")

    # Extract text
    print("Step 1/4 — Extracting text from PDF...")
    pages = extract_pages(pdf_path, skip_last_n=SKIP_LAST_N_PAGES)
    print(f"  Extracted {len(pages)} pages (skipped last {SKIP_LAST_N_PAGES} pages)\n")

    # Split into chapters
    print("Step 2/4 — Splitting into chapters...")
    chapters = split_into_chapters(pages)
    print(f"  Found {len(chapters)} chapters:\n")
    for ch in chapters:
        word_count = len(ch["text"].split())
        print(f"    {ch['index']:02d}. {ch['title']} ({word_count:,} words)")
    print()

    # Synthesize + export each chapter 
    print("Step 3/4 — Synthesizing audio (this will take a while if I still dey use CPU)...\n")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []
    total_start = time.time()

    for ch in chapters:
        ch_start = time.time()
        idx = ch["index"]
        title = ch["title"]
        slug = ch["slug"]
        filename = f"{idx:02d}_{slug}.mp3"
        mp3_path = os.path.join(OUTPUT_DIR, filename)

        print(f"Chapter {idx:02d}: {title}")

        # If there's like an output, let's skip
        if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 0:
            print(f"Already done — skipping.\n")
            results.append({
                "chapter": idx,
                "title": title,
                "file": filename,
                "duration": "cached",
            })
            continue

        # Break chapter text into TTS-safe chunks
        chunks = split_into_chunks(ch["text"])
        print(f"    {len(chunks)} chunks to synthesize...")

        # Synthesize
        sr_holder = []
        audio = synthesize_chunks(chunks, sample_rate_out=sr_holder)
        sample_rate = sr_holder[0] if sr_holder else 24000

        if len(audio) == 0:
            print(f"    ⚠ No audio produced for this chapter — skipping.\n")
            continue

        # Export to MP3 as cousin ken requested
        mp3_path = export_mp3(audio, filename, sample_rate=sample_rate)

        elapsed = time.time() - ch_start
        duration = duration_str(audio, sample_rate)

        print(f"    ✓ Saved: {filename}")
        print(f"      Duration: {duration} | Render time: {elapsed:.1f}s\n")

        results.append(
            {
                "chapter": idx,
                "title": title,
                "file": filename,
                "duration": duration,
            }
        )

    # Summary
    total_elapsed = time.time() - total_start
    print(f"\n{'═' * 60}")
    print(f"  Step 4/4 — Done! Summary")
    print(f"{'═' * 60}")
    print(f"\n  Total time: {total_elapsed / 60:.1f} minutes")
    print(f"  Output folder: {os.path.abspath(OUTPUT_DIR)}/\n")
    print(f"  Files generated:\n")
    for r in results:
        print(f"    {r['chapter']:02d}. {r['title']}")
        print(f"        → {r['file']} ({r['duration']})")
    print()


if __name__ == "__main__":
    main()