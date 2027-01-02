"""
What goes into a palm call and what comes out of a report: photos, the request body and the PDF.
"""

import base64
import binascii
import os
import re
from typing import IO, Any, Dict, Optional, Sequence, TypedDict, Union

from .exceptions import InvalidInputError, VedikaAPIError

_READING_ID_START = "palm_"


PalmImage = Union[bytes, bytearray, memoryview, str, "os.PathLike[str]", Dict[str, str], IO[bytes]]
"""A palm photo: image bytes, a path (``str`` or ``pathlib.Path``), a ``data:`` URI,
``{"base64": "..."}``, or an open binary file (anything with ``read()``)."""


class PalmHandPhoto(TypedDict):
    """One photo of a two-hand reading."""

    image: PalmImage
    hand: str  # "left" or "right"


class PalmHistoryMessage(TypedDict):
    """An earlier message of a question conversation."""

    role: str  # "user" or "assistant"
    content: str


class _PalmReportBrandingOptional(TypedDict, total=False):
    name: str
    logoBase64: str
    logoUrl: str
    accentColor: str  # a hex colour such as "#6d28d9"


class PalmReportBranding(_PalmReportBrandingOptional):
    """White-label settings for the PDF report (all keys optional)."""


def _bad_input(message: str) -> InvalidInputError:
    """An input mistake, raised before anything is sent: a VedikaAPIError and a ValueError."""
    return InvalidInputError(message)


def assert_palm_reading_id(value: Any, field_name: str = "reading_id") -> str:
    """Refuse an id that is not a palm reading id, before any request is sent."""
    if not isinstance(value, str) or not value.strip().startswith(_READING_ID_START):
        raise _bad_input("%s must be the palm_... id returned by palmistry.read" % field_name)
    return value.strip()


_BASE64_PHOTO_MIN_LENGTH = 512
_BASE64_PHOTO = re.compile(r"[A-Za-z0-9+/_\-\r\n]+={0,2}")


def _looks_like_base64_photo(text: str) -> bool:
    trimmed = text.strip()
    return len(trimmed) >= _BASE64_PHOTO_MIN_LENGTH and _BASE64_PHOTO.fullmatch(trimmed) is not None


def _unreadable_photo_message(text: Any) -> str:
    """The error text for a photo path that cannot be read; it never repeats a long string, which may be the photo."""
    hint = "If this is base64, pass {'base64': ...}."
    text = os.fsdecode(text)
    if len(text) > 120:
        return "Cannot read the photo file (%d characters). %s" % (len(text), hint)
    shown = text[:40] + ("..." if len(text) > 40 else "")
    return "Cannot read the photo file: %s (%d characters). %s" % (shown, len(text), hint)


MAX_QUESTION_IMAGES = 600
_QUESTION_BASE64 = re.compile(r"^[A-Za-z0-9+/\r\n]{16,}={0,2}$")


#: ``code`` values the API sends for a refused photo (HTTP 400, not charged).
IMAGE_INPUT_ERROR_CODES = frozenset({
    "IMAGE_INPUT_REQUIRES_PRO_ULTRA",
    "IMAGE_INPUT_TOO_MANY",
    "IMAGE_INPUT_TOO_LARGE",
    "IMAGE_INPUT_UNSUPPORTED_TYPE",
    "IMAGE_INPUT_INVALID",
    "IMAGE_INPUT_INVALID_URL",
})


def encode_question_image(image) -> str:
    """A photo to send with a question: bytes, ``{"base64": ...}``, a ``data:``
    URI, bare base64 or a public https URL. A file path is not read: pass
    ``Path(...).read_bytes()``.
    """
    if isinstance(image, (bytes, bytearray, memoryview, dict)):
        return encode_palm_image(image)
    if isinstance(image, str):
        text = image.strip()
        if text.startswith(("data:", "https://")) or _QUESTION_BASE64.match(text):
            return text
    raise _bad_input(
        "A question image must be bytes, a data: URI, base64 or an https URL; pass file contents as bytes"
    )


def encode_question_images(images) -> list:
    if isinstance(images, (str, bytes, dict)):
        raise _bad_input("images must be a list")
    items = list(images)
    if len(items) > MAX_QUESTION_IMAGES:
        raise _bad_input(f"Send at most {MAX_QUESTION_IMAGES} images per question")
    return [encode_question_image(item) for item in items]


def encode_palm_image(image: PalmImage) -> str:
    """The base64 text the API expects for a photo.

    Accepts bytes, a file path (``str`` or ``pathlib.Path``), a ``data:`` URI,
    ``{"base64": "..."}`` and an open binary file. Raises ``InvalidInputError`` (a ``VedikaAPIError`` and a
    ``ValueError``) for an empty or unreadable photo.
    """
    if isinstance(image, (bytes, bytearray, memoryview)):
        data = bytes(image)
        if not data:
            raise _bad_input("The photo is empty")
        return base64.b64encode(data).decode("ascii")
    if isinstance(image, dict):
        text = image.get("base64")
        if not isinstance(text, str) or not text.strip():
            raise _bad_input("The base64 photo is empty")
        return text.strip()
    if isinstance(image, str) and image.startswith("data:"):
        return image
    if isinstance(image, (str, os.PathLike)):
        if isinstance(image, str) and not image.strip():
            raise _bad_input("The photo path is empty")
        # A long string of base64 characters is a photo, not a path.
        if isinstance(image, str) and _looks_like_base64_photo(image):
            return image.strip()
        try:
            with open(image, "rb") as handle:
                data = handle.read()
        except OSError:
            raise _bad_input(_unreadable_photo_message(os.fspath(image))) from None
        if not data:
            raise _bad_input("The photo file is empty")
        return base64.b64encode(data).decode("ascii")
    reader = getattr(image, "read", None)
    if callable(reader):
        data = reader()
        if isinstance(data, str) or not data:
            raise _bad_input("The photo file must be open in binary mode and not empty")
        return base64.b64encode(bytes(data)).decode("ascii")
    raise _bad_input("image must be bytes, a file path, a data: URI, {'base64': ...} or an open binary file")


def build_palm_read_body(
    image: Optional[PalmImage] = None,
    *,
    hand: Optional[str] = None,
    images: Optional[Sequence[PalmHandPhoto]] = None,
    dominant_hand: Optional[str] = None,
    language: Optional[str] = None,
    overlay: Optional[bool] = None,
    depth: Optional[str] = None,
    question: Optional[str] = None,
    birth_details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """The JSON body of an ``ai-reading`` call."""
    if (image is None) == (images is None):
        raise _bad_input("Send either image (one photo) or images (one or two photos), not both and not neither")
    body: Dict[str, Any] = {}
    if image is not None:
        body["image"] = encode_palm_image(image)
        if hand is not None:
            body["hand"] = hand
    else:
        if not isinstance(images, (list, tuple)) or not 1 <= len(images) <= 2:
            raise _bad_input("images must hold one or two photos")
        body["images"] = [
            {"image": encode_palm_image(entry["image"]), "hand": entry["hand"]} for entry in images
        ]
    if dominant_hand is not None:
        body["dominantHand"] = dominant_hand
    if language is not None:
        body["language"] = language
    if overlay is not None:
        body["overlay"] = overlay
    if depth is not None:
        body["depth"] = depth
    if question is not None:
        body["question"] = question
    if birth_details is not None:
        body["birthDetails"] = dict(birth_details)
    return body


def decode_palm_pdf(pdf_base64: Any) -> bytes:
    """The PDF file from a report's ``pdfBase64``. Raises ``VedikaAPIError`` if it is not a PDF."""
    if not isinstance(pdf_base64, str) or not pdf_base64:
        raise VedikaAPIError("The report response carried no PDF")
    try:
        data = base64.b64decode(pdf_base64, validate=True)
    except (binascii.Error, ValueError):
        raise VedikaAPIError("The report response did not hold a PDF") from None
    if not data.startswith(b"%PDF"):
        raise VedikaAPIError("The report response did not hold a PDF")
    return data
