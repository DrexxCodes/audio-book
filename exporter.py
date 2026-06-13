"""
exporter.py 004
Converts a numpy audio array to an MP3 file using pydub + ffmpeg as per cousin ken's rq.
"""

import os
import numpy as np
import soundfile as sf
from pydub import AudioSegment
from config import OUTPUT_DIR, MP3_BITRATE


def export_mp3(
    audio: np.ndarray,
    filename: str,
    sample_rate: int = 24000,
) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Step 1: Write to a temporary WAV using soundfile
    wav_path = os.path.join(OUTPUT_DIR, filename.replace(".mp3", "_tmp.wav"))
    mp3_path = os.path.join(OUTPUT_DIR, filename)

    try:
        # Ensure float32, clip to [-1, 1]
        audio = np.clip(audio.astype(np.float32), -1.0, 1.0)
        sf.write(wav_path, audio, sample_rate, subtype="PCM_16")

        # Step 2: Convert WAV → MP3 via pydub
        segment = AudioSegment.from_wav(wav_path)
        segment.export(mp3_path, format="mp3", bitrate=MP3_BITRATE)

    finally:
        # Clean up the temp WAV
        if os.path.exists(wav_path):
            os.remove(wav_path)

    return os.path.abspath(mp3_path)


def duration_str(audio: np.ndarray, sample_rate: int = 24000) -> str:
    """Return a human-readable duration string for an audio array."""
    seconds = len(audio) / sample_rate
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins}m {secs}s"
