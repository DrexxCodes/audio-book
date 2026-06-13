"""
synthesizer.py 005
Converts a list of text chunks into a single numpy audio array
using Kokoro TTS
"""

import numpy as np
from kokoro import KPipeline
from config import VOICE, LANG, VERBOSE


_pipeline: KPipeline | None = None


def _get_pipeline() -> KPipeline:
    """We gonna lazy load the model so it can be used offline."""
    global _pipeline
    if _pipeline is None:
        if VERBOSE:
            print(f"Loading Kokoro pipeline (voice: {VOICE}, lang: {LANG})...")
        _pipeline = KPipeline(lang_code=LANG)
    return _pipeline


def synthesize_chunks(chunks: list[str], sample_rate_out: list[int] = None) -> np.ndarray:
    """
    so here's how this shit works:
    -------
    Synthesize a list of text chunks into a single audio array.
    -------
    It takes the following args

    Args:
        chunks:           List of text strings (TTS-safe, under MAX_CHUNK_CHARS each).
        sample_rate_out:  Optional list to receive the sample rate (pass a mutable list).

    Returns:
        Concatenated numpy float32 audio array (mono).
    """
    pipeline = _get_pipeline()
    audio_parts = []
    total = len(chunks)

    for i, chunk in enumerate(chunks, start=1):
        if VERBOSE:
            print(f"    Chunk {i}/{total} ({len(chunk)} chars)...", end="", flush=True)

        # Kokoro generator: yields (graphemes, phonemes, audio_array)
        # We no really send all those yields sha, just the audio
        chunk_audio = []
        for result in pipeline(chunk, voice=VOICE, speed=1.0):
            audio = result[2]  # third element is the numpy array
            if audio is not None and len(audio) > 0:
                chunk_audio.append(audio)

        if chunk_audio:
            combined = np.concatenate(chunk_audio)
            audio_parts.append(combined)

            # Capture sample rate from the pipeline if requested
            if sample_rate_out is not None and len(sample_rate_out) == 0:
                sample_rate_out.append(pipeline.hps.data.sampling_rate
                                       if hasattr(pipeline, 'hps') else 24000)

        if VERBOSE:
            print(" done")

    if not audio_parts:
        return np.array([], dtype=np.float32)

    # Add a short silence between chunks to make it less choppy (0.3s at 24kHz)
    sr = 24000
    silence = np.zeros(int(sr * 0.3), dtype=np.float32)
    result_parts = []
    for part in audio_parts:
        result_parts.append(part)
        result_parts.append(silence)

    return np.concatenate(result_parts)
