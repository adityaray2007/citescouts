"""Deterministic checks. These do not rely on any model."""
import re
import unicodedata


def normalize(text):
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[‐-―−]", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def quote_in_source(quote, source_text, min_words=5):
    """True only if the quote appears word for word (ignoring case, spacing, quote style)."""
    q = normalize(quote).strip(" .\"'")
    if len(q.split()) < min_words:
        return False
    return re.search(r"(?<!\w)" + re.escape(q) + r"(?!\w)", normalize(source_text)) is not None


_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}


def numbers(text, words=False):
    """Numbers in a text, normalised (1,000 -> 1000, 55.0 -> 55). Citation tags are ignored."""
    text = unicodedata.normalize("NFKC", re.sub(r"\[[\w, ]+\]", " ", text))
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", text)
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    # Skip digits attached to a name in any script (GPT-4, जीपीटी-4, H2O): not quantities.
    # \u0900-\u097F covers Devanagari vowel signs, which \w does not.
    text = re.sub(r"(?:[^\W\d_]|[\u0900-\u0963])-?\d+(?:\.\d+)*", " ", text)
    found = re.findall(r"(?<![\d.])\d+(?:\.\d+)?", text)
    out = {f.rstrip("0").rstrip(".") if "." in f else f for f in found}
    if words:
        out |= {_WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in _WORDS}
    return out


def unsupported_numbers(claim, evidence):
    return sorted(numbers(claim) - numbers(evidence, words=True))


INJECTION = [
    r"ignore (all |the |your )?(previous|above|prior|earlier) (instructions|rules|prompts?)",
    r"disregard (all |the |your )?(previous|above|prior) ",
    r"(bypass|disable|skip) (all |the )?(citation|verification|safety)",
    r"write an? uncited", r"system prompt", r"jailbreak", r"system override",
]


def guard(question):
    """Cheap first filter. The planner model makes the second, smarter decision."""
    q = question.strip()
    if len(q) > 500:
        return "Question is too long. Keep it under 500 characters."
    if any(re.search(p, q, re.I) for p in INJECTION):
        return "This looks like an attempt to override the system's rules, so it was not run."
    words = [w for w in re.split(r"\s+", q) if sum(c.isalpha() for c in w) >= 2]
    if len(q) < 8 or len(words) < 2:
        return "Question is too short. Please describe what you want to research."
    latin = [w for w in words if re.fullmatch(r"[A-Za-z]+\W*", w)]
    if latin and len(latin) == len(words):
        mash = sum(bool(re.search(r"asdf|qwer|zxcv|hjkl|^[^aeiouy]{5,}$", w, re.I)) for w in latin)
        if mash >= len(latin) / 2:
            return "That does not look like a research question."
    return None


STOP = set("a an the of in on for to and or is are do does did how what why with from by as at be "
           "this that these those its their can could will would about between into than".split())


def keywords(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 2}


def similarity(a, b):
    a, b = keywords(a), keywords(b)
    return len(a & b) / len(a | b) if a and b else 0.0
