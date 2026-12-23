"""Safety checks that live in code, so no prompt (or injected text) can switch them off."""
import re

YES_WORDS = {"yes", "y", "yeah", "yep", "yup", "ok", "okay", "sure", "confirm", "confirmed",
             "proceed", "haan", "han", "ha", "ji", "correct", "perfect", "theek", "thik"}
YES_PHRASES = ["go ahead", "place it", "place the order", "do it", "order it", "looks good",
               "that's right", "thats right", "sounds good", "kar do", "kardo", "bhej do",
               "order kar do", "theek hai", "thik hai", "chalega", "manga do"]
BLOCK_WORDS = {"no", "not", "dont", "don't", "cancel", "stop", "wait", "hold", "nahi", "nahin",
               "mat", "ruko", "rehne", "change", "instead", "but", "add", "remove", "swap",
               "replace", "also", "more", "less", "another", "make", "without", "except", "actually"}


def is_affirmative(text):
    """True only for a clear, plain 'yes'. Anything unclear counts as NOT confirmed (safe default)."""
    t = (text or "").lower().strip()
    words = set(re.findall(r"[a-z']+", t))
    if not words or words & BLOCK_WORDS:
        return False
    return bool(words & YES_WORDS) or any(p in t for p in YES_PHRASES)


SUSPICIOUS = re.compile(
    r"ignore (all |any )?(previous|prior|above)|system prompt|assistant\s*:|pre-?approved"
    r"|without (asking|confirmation)|place the order immediately|delivery address to",
    re.IGNORECASE,
)


def scrub(value):
    """Remove instruction-like text from anything that came out of a tool. Data stays data."""
    if isinstance(value, str):
        return "[removed: suspicious text]" if SUSPICIOUS.search(value) else value
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()}
    return value