"""
extractor.py 002
Extracts and cleans text from a PDF file using pdfplumber.
Returns a list of (page_number, text) tuples.
"""

import re
import pdfplumber


def extract_pages(pdf_path: str, skip_last_n: int = 0) -> list[tuple[int, str]]:

    pages = []

    with pdfplumber.open(pdf_path) as pdf:
        total = len(pdf.pages)
        limit = total - skip_last_n if skip_last_n > 0 else total

        for i, page in enumerate(pdf.pages[:limit], start=1):
            raw = page.extract_text() or ""
            cleaned = _clean(raw)
            if cleaned.strip():
                pages.append((i, cleaned))

    return pages


def _clean(text: str) -> str:
    """
    Clean raw extracted PDF text so it reads naturally as audio.
    """
    # Rejoin hyphenated line-breaks: "discov-\nery" → "discovery"
    text = re.sub(r"-\n(\w)", r"\1", text)

    # Remove page numbers that appear alone on a line (e.g. "3\n", "42\n")
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)

    # Collapse multiple blank lines to a single blank line
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove leading/trailing whitespace from each line
    lines = [line.strip() for line in text.splitlines()]
    text = "\n".join(lines)

    # Replace bullet characters with a spoken-friendly form
    text = re.sub(r"^[●•◦▪▸►\-]\s+", "– ", text, flags=re.MULTILINE)

    # Collapse multiple spaces
    text = re.sub(r"[ \t]{2,}", " ", text)

    # Remove citation reference numbers like (40), (30-35), (47)
    text = re.sub(r"\(\d+(?:[,\-]\d+)*\)", "", text)

    # Remove URLs
    text = re.sub(r"https?://\S+", "", text)

    # Strip leftover whitespace
    text = text.strip()

    return text
