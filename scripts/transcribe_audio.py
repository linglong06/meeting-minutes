#!/usr/bin/env python3
"""
Audio transcription script using local Whisper model.
Supports multiple audio formats: mp3, wav, m4a, flac, ogg, etc.

Usage:
    python transcribe_audio.py <audio_file> [--model <model_name>] [--language <lang>] [--output <output_file>]

Examples:
    python transcribe_audio.py meeting.mp3
    python transcribe_audio.py recording.m4a --model medium --language zh
    python transcribe_audio.py audio.wav --output transcript.txt
"""

import argparse
import json
import sys
from pathlib import Path


def check_whisper_installed():
    """Check if whisper is installed."""
    try:
        import whisper
        return True
    except ImportError:
        return False


def transcribe_audio(
    audio_path: str,
    model_name: str = "base",
    language: str = None,
    output_path: str = None,
    verbose: bool = True
) -> dict:
    """
    Transcribe audio file using Whisper.

    Args:
        audio_path: Path to audio file
        model_name: Whisper model size (tiny, base, small, medium, large)
        language: Language code (e.g., 'zh', 'en', 'ja'). Auto-detects if None.
        output_path: Path to save transcript. Prints to stdout if None.
        verbose: Print progress messages

    Returns:
        dict with 'text', 'segments', and 'language' keys
    """
    import whisper

    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if verbose:
        print(f"Loading Whisper model: {model_name}", file=sys.stderr)

    model = whisper.load_model(model_name)

    if verbose:
        print(f"Transcribing: {audio_path.name}", file=sys.stderr)

    # Transcribe with options
    options = {}
    if language:
        options['language'] = language

    result = model.transcribe(str(audio_path), **options)

    # Prepare output
    output = {
        "text": result["text"].strip(),
        "language": result.get("language", "unknown"),
        "segments": []
    }

    # Extract segments with timestamps
    for seg in result.get("segments", []):
        output["segments"].append({
            "start": seg["start"],
            "end": seg["end"],
            "text": seg["text"].strip()
        })

    # Output results
    if output_path:
        output_file = Path(output_path)
        output_file.write_text(output["text"], encoding="utf-8")
        if verbose:
            print(f"Transcript saved to: {output_file}", file=sys.stderr)
    else:
        print(output["text"])

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe audio files using local Whisper model"
    )
    parser.add_argument(
        "audio_file",
        help="Path to audio file (mp3, wav, m4a, flac, ogg, etc.)"
    )
    parser.add_argument(
        "--model", "-m",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base)"
    )
    parser.add_argument(
        "--language", "-l",
        default=None,
        help="Language code (e.g., zh, en, ja). Auto-detects if not specified."
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path for transcript (prints to stdout if not specified)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output full result as JSON (includes segments with timestamps)"
    )

    args = parser.parse_args()

    if not check_whisper_installed():
        print("Error: whisper is not installed.", file=sys.stderr)
        print("Install with: pip install openai-whisper", file=sys.stderr)
        sys.exit(1)

    try:
        result = transcribe_audio(
            audio_path=args.audio_file,
            model_name=args.model,
            language=args.language,
            output_path=args.output,
            verbose=True
        )

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Transcription error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
