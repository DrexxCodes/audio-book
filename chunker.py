"""
chunker.py 003
Splits the extracted page text into named chapters/parts,
then further breaks each chapter into TTS-safe text chunks so we don't stress the model.
"""

import re
from config import MAX_CHUNK_CHARS


# So like, from the TOC I'll list the chapters
KNOWN_CHAPTERS = [
    "Background",
    "Purpose of the Scrum Guide Expansion Pack",
    "Scrum in a Nutshell",
    "Supporting and Complementary Theory",
    "The Three Pillars of Scrum's Empirical Process Control",
    "The Scrum Values",
    "More Supporting and Complementary Theory",
    "The Scrum Roles in the Expansion Pack",
    "The Scrum Artifacts in the Expansion Pack",
    "The Scrum Events in the Expansion Pack",
    "Multi-Scrum-Team Products",
    "End Note",
    "Scrum Expanded on One Page",
    "Expansion Log",
    "Appendix",
]


def split_into_chapters(pages: list[tuple[int, str]]) -> list[dict]:
    # Filter out TOC pages: they contain dotted leaders like which kokoro will try to read 😂😂😂
    content_pages = [
        (pnum, text) for pnum, text in pages
        if not _is_toc_page(text)
    ]

    # Join all content page text into one big string
    full_text = "\n\n".join(text for _, text in content_pages)

    chapters = []
    remaining = full_text

    for i, heading in enumerate(KNOWN_CHAPTERS):
        # Match heading as a standalone line (not embedded in dotted TOC)
        # The heading must appear at the start of a line, possibly after whitespace
        pattern = r"(?m)^" + re.escape(heading) + r"\s*$"
        match = re.search(pattern, remaining)

        if not match:
            continue

        # Everything before this heading stays with the previous chapter
        before = remaining[: match.start()].strip()
        if before and chapters:
            chapters[-1]["text"] += "\n\n" + before

        remaining = remaining[match.start():]

        # Find where the NEXT known chapter starts
        next_start = len(remaining)
        for next_heading in KNOWN_CHAPTERS[i + 1:]:
            next_pattern = r"(?m)^" + re.escape(next_heading) + r"\s*$"
            next_match = re.search(next_pattern, remaining)
            if next_match:
                next_start = next_match.start()
                break

        chapter_text = remaining[:next_start].strip()
        remaining = remaining[next_start:]

        chapters.append({
            "index": len(chapters) + 1,
            "title": heading,
            "slug": _slugify(heading),
            "text": chapter_text,
        })

    # Any remaining text becomes a final chapter if substantial
    if remaining.strip() and len(remaining.strip()) > 200:
        chapters.append({
            "index": len(chapters) + 1,
            "title": "Additional Content",
            "slug": "additional_content",
            "text": remaining.strip(),
        })

    return chapters


def _is_toc_page(text: str) -> bool:
    """Detect if a page is a Table of Contents page (has dotted leaders)."""
    # TOC pages have many lines with repeated dots followed by a page number
    dot_lines = len(re.findall(r"\.{5,}\s*\d+", text))
    return dot_lines >= 3


def split_into_chunks(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """
    Break a chapter's text into TTS-safe chunks by accumulating paragraphs.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]

    chunks = []
    current = ""

    for para in paragraphs:
        if len(para) > max_chars:
            # Split at sentence boundaries
            sentences = _split_sentences(para)
            for sentence in sentences:
                if len(current) + len(sentence) + 1 <= max_chars:
                    current = (current + " " + sentence).strip()
                else:
                    if current:
                        chunks.append(current)
                    if len(sentence) > max_chars:
                        chunks.extend(_hard_split(sentence, max_chars))
                        current = ""
                    else:
                        current = sentence
        else:
            if len(current) + len(para) + 2 <= max_chars:
                current = (current + "\n\n" + para).strip() if current else para
            else:
                if current:
                    chunks.append(current)
                current = para

    if current:
        chunks.append(current)

    return [c.strip() for c in chunks if c.strip()]


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def _hard_split(text: str, max_chars: int) -> list[str]:
    words = text.split()
    chunks = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 <= max_chars:
            current = (current + " " + word).strip()
        else:
            if current:
                chunks.append(current)
            current = word
    if current:
        chunks.append(current)
    return chunks


def _slugify(title: str) -> str:
    slug = title.lower()
    slug = re.sub(r"[''']", "", slug)
    slug = re.sub(r"[^a-z0-9]+", "_", slug)
    slug = slug.strip("_")
    return slug[:60]
