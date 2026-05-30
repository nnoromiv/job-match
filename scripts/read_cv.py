from __future__ import annotations

import importlib
import os
import sys
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from typing import Protocol, cast


class PdfPage(Protocol):
    def extract_text(self) -> str | None:
        ...


class PdfDocument(Protocol):
    pages: Sequence[PdfPage]


class PdfPlumberModule(Protocol):
    def open(self, path: str) -> AbstractContextManager[PdfDocument]:
        ...


class PypdfModule(Protocol):
    PdfReader: Callable[[str], PdfDocument]


def load_pdfplumber() -> PdfPlumberModule:
    try:
        return cast(PdfPlumberModule, importlib.import_module("pdfplumber"))
    except ImportError as exc:
        raise ImportError("pdfplumber library is required for the primary CV extraction path.") from exc


def load_pypdf() -> PypdfModule:
    try:
        return cast(PypdfModule, importlib.import_module("pypdf"))
    except ImportError as exc:
        raise ImportError("pypdf library is required for the fallback CV extraction path.") from exc


def extract_with_pdfplumber(pdf_path: str) -> str:
    pdfplumber = load_pdfplumber()
    pages: list[str] = []

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                pages.append(f"[Page {i + 1}]\n{text.strip()}")

    return "\n\n".join(pages)


def extract_with_pypdf(pdf_path: str) -> str:
    pypdf = load_pypdf()
    reader = pypdf.PdfReader(pdf_path)
    pages: list[str] = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages.append(f"[Page {i + 1}]\n{text.strip()}")

    return "\n\n".join(pages)


def extract_cv_text(pdf_path: str) -> str:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"CV file not found: {pdf_path}")

    if not pdf_path.lower().endswith('.pdf'):
        raise ValueError(f"Unsupported file format: {pdf_path}. Only PDF files are supported.")

    try:
        text = extract_with_pdfplumber(pdf_path)

        if text.strip():
            return text

        raise ValueError("pdfplumber returned empty text.")
    except ImportError:
        pass
    except Exception:
        pass

    try:
        text = extract_with_pypdf(pdf_path)

        if text.strip():
            return text

        raise ValueError("pypdf returned empty text.")
    except ImportError:
        pass

    raise RuntimeError("Failed to extract text from CV. Please ensure you have either pdfplumber or pypdf installed and that the PDF is not encrypted or corrupted.")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python read_cv.py <path_to_cv.pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    try:
        text = extract_cv_text(pdf_path)

        if not text.strip():
            print("WARNING: No text extracted. The PDF may be image-based (scanned).", file=sys.stderr)
            print("Consider using an OCR tool on the PDF first.", file=sys.stderr)
            sys.exit(1)

        line_count = len(text.splitlines())
        word_count = len(text.split())
        print("=== CV EXTRACTED ===")
        print(f"File: {pdf_path}")
        print(f"Words: {word_count} | Lines: {line_count}")
        print("====================\n")
        print(text)

    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
