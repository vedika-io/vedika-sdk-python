"""Agent mode: stream an answer, and when the model asks a question, show the
options and send the pick back on the same conversation.

    VEDIKA_API_KEY=vk_live_... python examples/ask_user.py
"""

import os

from vedika import VedikaAPIError, VedikaClient

client = VedikaClient(api_key=os.environ["VEDIKA_API_KEY"])
birth = {
    "datetime": "1990-06-15T14:30:00+05:30",
    "latitude": 28.6139,
    "longitude": 77.209,
    "timezone": "+05:30",
}


def main() -> None:
    stream = client.stream_question("Mere liye kya zyada important hai abhi?", birth)
    print("request id:", stream.request_id)
    while True:
        final = stream.final_answer()
        print(final.answer)
        if final.ask_user is None:
            return
        picks = []
        for q in final.ask_user.questions:
            for i, option in enumerate(q.options, 1):
                print(f"  {i}. {option.label}{' (recommended)' if option.recommended else ''}")
            answer = input(f"{q.header}: ").strip()
            # a number picks an option; any other text is the user's own words
            picks.append(q.options[int(answer) - 1].label if answer.isdigit() and 0 < int(answer) <= len(q.options) else answer)
        stream = client.reply_to_ask_user(picks, birth, conversation_id=final.conversation_id)


if __name__ == "__main__":
    try:
        main()
    except VedikaAPIError as error:
        print(f"{error} (request {error.request_id})")
        raise SystemExit(1)
