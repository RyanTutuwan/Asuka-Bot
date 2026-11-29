import re
from rapidfuzz import fuzz
import database


def detect_greeting(message_text):
    if not re.search(r"\basuka\b", message_text, re.IGNORECASE):
        return None

    message = message_text.lower()
    words = re.findall(r"[\w']+", message)

    greetings = database.get_greetings()

    for greeting, response in greetings:
        greeting_words = greeting.split()
        length = len(greeting_words)

        for i in range(len(words) - length + 1):
            phrase = " ".join(words[i:i + length])

            score = fuzz.ratio(phrase, greeting)

            if score >= 80:
                return response

    return None