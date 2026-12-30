"""Files sent with a question (``attachments``), such as an old reading as a PDF.

A PDF is read page by page, tables included.
We add no limit on the number of files or pages beyond the 25 MB request body. A PDF may
have at most 600 pages and no password, and everything sent must fit in 1,000,000 tokens.
Send a larger PDF by link: ``{"type": "document", "source": {"type": "url", "url": ...}}``.
"""

from __future__ import annotations

import base64
from typing import Any, Dict, List

from .exceptions import InvalidInputError

#: ``code`` values the API sends for a refused file. None is charged. ``READER_BUSY`` and
#: ``UNAVAILABLE`` are HTTP 503 and may be sent again; the others are HTTP 400.
ATTACHMENT_INPUT_ERROR_CODES = frozenset({
    "ATTACHMENT_INPUT_REQUIRES_PRO_ULTRA",
    "ATTACHMENT_INPUT_TOO_LONG",
    "ATTACHMENT_INPUT_INVALID_URL",
    "ATTACHMENT_INPUT_UNSUPPORTED_TYPE",
    "ATTACHMENT_INPUT_REJECTED",
    "ATTACHMENT_INPUT_UNREADABLE",
    "ATTACHMENT_INPUT_INVALID",
    "ATTACHMENT_INPUT_READER_BUSY",
    "ATTACHMENT_INPUT_UNAVAILABLE",
})

_PDF = "application/pdf"
_PDF_URI = "data:application/pdf;base64,"


def encode_question_file(file: Dict[str, Any]) -> Dict[str, Any]:
    """One file as the API takes it.

    ``file`` is ``{"data": ..., "media_type": ..., "title": ...}``. ``data`` is the
    bytes of a PDF (or their base64), or the text of a text file. ``media_type`` is
    ``application/pdf``, ``text/plain``, ``text/csv``, ``text/markdown`` or
    ``application/json``. A file path is not read: pass ``Path(...).read_bytes()``.
    A dict that already has a ``source`` is the API's own block and is sent as it is.
    """
    if not isinstance(file, dict):
        raise InvalidInputError("A file must be a dict with data and media_type; pass file contents as bytes")
    if "source" in file:
        return file
    data, media_type = file.get("data"), file.get("media_type")
    if not isinstance(media_type, str) or not media_type:
        raise InvalidInputError("A file needs its media_type, such as 'application/pdf'")
    if isinstance(data, (bytearray, memoryview)):
        data = bytes(data)
    if not isinstance(data, (bytes, str)):
        raise InvalidInputError("data must be the file contents: bytes or text")
    if media_type == _PDF:
        text = base64.b64encode(data).decode("ascii") if isinstance(data, bytes) else data.strip()
        text = text[len(_PDF_URI):] if text.startswith(_PDF_URI) else text
    else:
        try:
            text = data.decode("utf-8") if isinstance(data, bytes) else data
        except UnicodeDecodeError:
            raise InvalidInputError("A text file must be UTF-8") from None
    if not text.strip():
        raise InvalidInputError("The file is empty")
    kind = "base64" if media_type == _PDF else "text"
    block: Dict[str, Any] = {"type": "document", "source": {"type": kind, "media_type": media_type, "data": text}}
    if file.get("title"):
        block["title"] = file["title"]
    return block


def encode_question_files(files: Any) -> List[Dict[str, Any]]:
    if isinstance(files, (str, bytes, dict)):
        raise InvalidInputError("attachments must be a list")
    items = list(files)
    return [encode_question_file(item) for item in items]
