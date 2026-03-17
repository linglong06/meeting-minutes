#!/usr/bin/env python3
"""
OCR image processing script for extracting text from images.
Supports multiple OCR backends: pytesseract, paddleocr, easyocr.

Usage:
    python ocr_image.py <image_path> [--backend <backend>] [--output <output_file>]

Examples:
    python ocr_image.py whiteboard.jpg
    python ocr_image.py slide.png --backend paddleocr --lang ch
    python ocr_image.py photo.jpg --output ocr_result.txt
"""

import argparse
import json
import sys
from pathlib import Path


def check_pytesseract():
    """Check if pytesseract is available."""
    try:
        import pytesseract
        return True
    except ImportError:
        return False


def check_paddleocr():
    """Check if paddleocr is available."""
    try:
        from paddleocr import PaddleOCR
        return True
    except ImportError:
        return False


def check_easyocr():
    """Check if easyocr is available."""
    try:
        import easyocr
        return True
    except ImportError:
        return False


def ocr_pytesseract(image_path: str, lang: str = "chi_sim+eng") -> dict:
    """Use pytesseract for OCR."""
    import pytesseract
    from PIL import Image

    img = Image.open(image_path)
    text = pytesseract.image_to_string(img, lang=lang)

    # Get bounding boxes for structured output
    data = pytesseract.image_to_data(img, lang=lang, output_type=pytesseract.Output.DICT)

    segments = []
    for i, word in enumerate(data['text']):
        if word.strip():
            segments.append({
                "text": word,
                "bbox": {
                    "x": data['left'][i],
                    "y": data['top'][i],
                    "width": data['width'][i],
                    "height": data['height'][i]
                },
                "confidence": data['conf'][i]
            })

    return {
        "text": text.strip(),
        "segments": segments,
        "backend": "pytesseract"
    }


def ocr_paddleocr(image_path: str, lang: str = "ch") -> dict:
    """Use PaddleOCR for OCR (better for Chinese)."""
    from paddleocr import PaddleOCR
    from PIL import Image
    import numpy as np

    # Initialize OCR (use angle classification for rotated text)
    ocr = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)

    img = Image.open(image_path)
    img_array = np.array(img)

    result = ocr.ocr(img_array, cls=True)

    text_lines = []
    segments = []

    if result and result[0]:
        for line in result[0]:
            box = line[0]  # Bounding box
            text_info = line[1]  # (text, confidence)
            text = text_info[0]
            confidence = float(text_info[1])

            text_lines.append(text)
            segments.append({
                "text": text,
                "bbox": {
                    "points": box  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                },
                "confidence": confidence
            })

    return {
        "text": "\n".join(text_lines),
        "segments": segments,
        "backend": "paddleocr"
    }


def ocr_easyocr(image_path: str, lang: list = None) -> dict:
    """Use EasyOCR for OCR."""
    import easyocr
    from PIL import Image
    import numpy as np

    if lang is None:
        lang = ['ch_sim', 'en']

    reader = easyocr.Reader(lang)
    img = Image.open(image_path)
    img_array = np.array(img)

    result = reader.readtext(img_array)

    text_lines = []
    segments = []

    for detection in result:
        box = detection[0]  # Bounding box
        text = detection[1]
        confidence = float(detection[2])

        text_lines.append(text)
        segments.append({
            "text": text,
            "bbox": {
                "points": box
            },
            "confidence": confidence
        })

    return {
        "text": "\n".join(text_lines),
        "segments": segments,
        "backend": "easyocr"
    }


def ocr_image(
    image_path: str,
    backend: str = "auto",
    lang: str = None,
    output_path: str = None,
    verbose: bool = True
) -> dict:
    """
    Perform OCR on an image.

    Args:
        image_path: Path to image file
        backend: OCR backend (auto, pytesseract, paddleocr, easyocr)
        lang: Language code
        output_path: Path to save result
        verbose: Print progress messages

    Returns:
        dict with 'text', 'segments', and 'backend' keys
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    # Auto-select backend
    if backend == "auto":
        if check_paddleocr():
            backend = "paddleocr"
        elif check_easyocr():
            backend = "easyocr"
        elif check_pytesseract():
            backend = "pytesseract"
        else:
            raise RuntimeError(
                "No OCR backend available. Install one of:\n"
                "  pip install paddleocr\n"
                "  pip install easyocr\n"
                "  pip install pytesseract (and install Tesseract OCR)"
            )

    if verbose:
        print(f"Using OCR backend: {backend}", file=sys.stderr)

    # Run OCR
    if backend == "pytesseract":
        lang = lang or "chi_sim+eng"
        result = ocr_pytesseract(image_path, lang)
    elif backend == "paddleocr":
        lang = lang or "ch"
        result = ocr_paddleocr(image_path, lang)
    elif backend == "easyocr":
        lang_list = [lang] if lang else ['ch_sim', 'en']
        result = ocr_easyocr(image_path, lang_list)
    else:
        raise ValueError(f"Unknown backend: {backend}")

    # Output results
    if output_path:
        output_file = Path(output_path)
        output_file.write_text(result["text"], encoding="utf-8")
        if verbose:
            print(f"OCR result saved to: {output_file}", file=sys.stderr)
    else:
        print(result["text"])

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from images using OCR"
    )
    parser.add_argument(
        "image_file",
        help="Path to image file (jpg, png, etc.)"
    )
    parser.add_argument(
        "--backend", "-b",
        default="auto",
        choices=["auto", "pytesseract", "paddleocr", "easyocr"],
        help="OCR backend to use (default: auto-detect)"
    )
    parser.add_argument(
        "--lang", "-l",
        default=None,
        help="Language code (e.g., ch, en, chi_sim)"
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path (prints to stdout if not specified)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output full result as JSON (includes bounding boxes)"
    )

    args = parser.parse_args()

    try:
        result = ocr_image(
            image_path=args.image_file,
            backend=args.backend,
            lang=args.lang,
            output_path=args.output,
            verbose=True
        )

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"OCR error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
