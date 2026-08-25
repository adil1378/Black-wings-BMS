"""Document text extraction helpers for Business Documents."""

from dataclasses import dataclass


SUPPORTED_TEXT_EXTENSIONS = {".txt"}


@dataclass(frozen=True)
class TextExtractionResult:
    text: str | None
    error: str | None


def extract_document_text(
    *,
    content: bytes,
    file_extension: str,
) -> TextExtractionResult:
    """Extract text from supported document bytes.

    Phase 1 intentionally supports plain TXT only. Other upload formats remain
    valid business documents, but are marked as not yet extractable for AI.
    """

    if file_extension.lower() not in SUPPORTED_TEXT_EXTENSIONS:
        return TextExtractionResult(
            text=None,
            error="Text extraction is not supported for this file type yet.",
        )

    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            return TextExtractionResult(
                text=None,
                error="Text extraction failed because the TXT file encoding is unsupported.",
            )

    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return TextExtractionResult(
            text=None,
            error="Text extraction produced no readable content.",
        )

    return TextExtractionResult(text=normalized, error=None)
