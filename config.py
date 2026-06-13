# ─────────────────────────────────────────────
#  Audiobook Converter Configuration(The 001)
# ─────────────────────────────────────────────

# Kokoro voice to use for narration.
# Common options: 'af_heart', 'af_bella', 'af_sarah', 'am_adam', 'am_michael'
# 'bf_emma', 'bf_isabella', 'bm_george', 'bm_lewis'
VOICE = "af_heart"

# Kokoro language code
LANG = "a"  # 'a' = American English, 'b' = British English

# Output directory for MP3 files
OUTPUT_DIR = "output"

# Max characters per TTS chunk (Kokoro handles ~500–800 chars comfortably)
MAX_CHUNK_CHARS = 600

# MP3 export quality (bitrate)
MP3_BITRATE = "128k"

# Pages to skip at the end (References section is not useful audio)
# Set to 0 to include everything
SKIP_LAST_N_PAGES = 8

# Chapter heading patterns — used to detect section splits.
# The extractor matches lines that look like top-level headings.
HEADING_MIN_WORDS = 1
HEADING_MAX_WORDS = 12

# If True, print progress for each chunk during synthesis
VERBOSE = True
