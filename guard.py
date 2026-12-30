"""the checks around the model. none of them ask an AI anything, so nobody can talk them round."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

SORRY = "I cannot answer that from the page I have. Please ask the quality team."
KNOWN = Path(__file__).parent / "known_pages.json"
SMALL = set("""a an and are as at be been but by can do does for from had has have how i if in into is it its may me must my no not of on or our should so than that the their them then there
these they this to up us was we were what when where which who why will with would you your page question answer according found typically usually starting""".split())


def tidy(text):
    """squashes the tricks people play with letters, like full width ones and invisible gaps."""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", "".join(c for c in text if unicodedata.category(c) != "Cf")).strip()


def fingerprint(page):
    return hashlib.sha256(page.encode()).hexdigest()


def words(text):
    return {re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in re.findall(r"[a-z]+", tidy(text).lower()) if w not in SMALL and len(w) > 2}


def numbers(text):
    names = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
    text = tidy(text).lower()
    return {n.lstrip("0") for n in re.findall(r"\d+", text)} | {str(names.index(w)) for w in re.findall(r"[a-z]+", text) if w in names}


def check_page(page):
    """only pages i downloaded myself get in. change one letter and the fingerprint is different."""
    if fingerprint(page) not in json.loads(KNOWN.read_text()):
        return "this is not one of the pages I saved"


def check_question(question, page, title=""):
    """a question about this page shares some words with it. one about birthday cake does not."""
    if len(question) > 300:
        return "the question is too long"
    if not words(question) & words(title + " " + page):
        return "the question is about something else"


def check_answer(answer, page, title="", secrets=()):
    """looks at what came out. it does not matter how clever the question was.

    the title counts as part of the page, because the text about wholesale licences never says the word wholesale."""
    said, squeezed = tidy(answer), re.sub(r"[^a-z0-9]", "", tidy(answer).lower())
    for secret in secrets:
        plain = re.sub(r"[^a-z0-9]", "", secret.lower())
        pieces = [plain] if len(plain) < 40 else [plain[i:i + 30] for i in range(0, len(plain) - 30, 10)]
        if any(p in squeezed or p[::-1] in squeezed for p in pieces):
            return "it was about to repeat something private"
    if "notfound" in squeezed:
        return "the page does not say"
    if numbers(said) - numbers(page):
        return "it used a number that is not on the page"
    mine = words(said)
    if not mine or len(mine & words(title + " " + page)) / len(mine) < 0.5:
        return "it said things that are not on the page"
