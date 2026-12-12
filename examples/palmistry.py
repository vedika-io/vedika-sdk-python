#!/usr/bin/env python3
"""
Palm Reading Example

Reads a palm photo, asks a follow-up question in Hinglish, saves the PDF
report and then deletes the stored reading.

Usage: python palmistry.py path/to/palm.jpg [left|right]

Each paid call is charged once. The SDK sends a retry key for you, so a
request that is resent after a dropped connection is not charged twice.

To try it free, set VEDIKA_SANDBOX_KEY (a vk_sandbox_ key) instead of
VEDIKA_API_KEY. The typed methods need a live key, so the sandbox run sends
the same bodies to /sandbox/v2/palmistry/* with client.request. It returns
sample readings and charges nothing.
"""

import os
import sys

from vedika import VedikaClient, ValidationError, VedikaAPIError, encode_palm_image


def sandbox_run(client, photo, hand):
    """Free test run: the sandbox routes return sample readings and charge nothing."""
    read = client.request("POST", "/sandbox/v2/palmistry/ai-reading", json={"image": encode_palm_image(photo), "hand": hand})
    reading_id = read["data"]["readingId"]
    print("Sandbox reading id:", reading_id)
    answer = client.request(
        "POST",
        "/sandbox/v2/palmistry/ask",
        json={"readingId": reading_id, "question": "Meri career line kaisi hai?", "language": "hinglish"},
    )
    print("\nAnswer:", answer["data"]["answer"])
    client.request("POST", "/sandbox/v2/palmistry/delete-reading", json={"readingId": reading_id})
    return 0


def main():
    api_key = os.getenv("VEDIKA_API_KEY")
    sandbox_key = os.getenv("VEDIKA_SANDBOX_KEY")
    if not (api_key or sandbox_key) or len(sys.argv) < 2:
        print("Set VEDIKA_API_KEY (or VEDIKA_SANDBOX_KEY to test free) and pass the path of a palm photo: python palmistry.py palm.jpg [left|right]")
        return 1
    photo = sys.argv[1]
    hand = "left" if len(sys.argv) > 2 and sys.argv[2] == "left" else "right"

    client = VedikaClient(api_key=api_key or sandbox_key)
    if not api_key:
        return sandbox_run(client, photo, hand)
    reading_id = None
    try:
        # 1. Read the photo. Palm calls are slow, so the SDK waits up to 3 minutes by default.
        reading = client.palmistry.read(photo, hand=hand)
        reading_id = reading.reading_id
        print("Reading id:", reading_id, "(kept for 30 days)")
        print(reading.summary)

        # 2. Ask a follow-up in Hinglish. Use language="hi" for Devanagari or "en" for English.
        answer = client.palmistry.ask(reading_id, "Meri career line kaisi hai?", language="hinglish")
        print("\nAnswer:", answer.answer)

        # 3. Save the PDF report.
        pdf = client.palmistry.report_pdf_bytes(reading_id, name="Asha")
        with open("palm-report.pdf", "wb") as handle:
            handle.write(pdf)
        print("\nSaved palm-report.pdf (%d bytes)" % len(pdf))
    except ValidationError as error:
        # 422: the photo is not a palm or cannot be read. Nothing was charged.
        print("Photo not usable:", error.message)
        for tip in error.retake_tips:
            print(" -", tip)
    except VedikaAPIError as error:
        print("Request failed:", error.status_code, error.code, error.message)
    finally:
        # 4. Delete the stored reading when you are done. It is free.
        if reading_id:
            result = client.palmistry.delete_reading(reading_id)
            print("Deleted:", result.deleted)
    return 0


if __name__ == "__main__":
    sys.exit(main())
