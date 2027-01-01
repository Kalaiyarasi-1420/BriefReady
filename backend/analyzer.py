import re

TOPICS = {
    "deliverable": ["website", "site", "app", "application", "poster"],
    "pages": ["page", "pages"],
    "features": ["login", "sign in", "signup", "payment", "chat", "blog", "cart"],
    "content": ["content", "photos", "images", "logo"],
    "design": ["design", "colour", "color", "modern", "simple"],
    "deadline": ["deadline", "quickly", "asap", "urgent", "soon", "tomorrow", "friday", "days"],
}
VAGUE = ["modern", "simple", "quickly", "asap", "urgent", "soon"]
QUESTIONS = {
    "deliverable": "What exactly should we build?",
    "pages": "How many pages do you need?",
    "features": "Which features do you want to add?",
    "content": "Who will provide the text,images,content?",
    "design": "Can you share example designs or colours?(Yes/No)",
    "deadline": "What exact date do you need it by?(Date/Month/Year)",
}


NUMBERS = {w: str(n) for n, w in enumerate(
    "one two three four five six seven eight nine ten".split(), 1)}
HEDGE = r"\b(maybe|might|probably|if possible|not sure)\b"
UNSURE = r"\b(maybe|might|probably|not sure|no idea|don't know|dont know|later|tbd|no rush)\b"
# The last cue before a word decides if it is wanted or not
NEGATIVE = (r"(?:don't|dont|do not|doesn't|does not) (?:need|want|require|include|add)"
            r"|don't|dont|do not|doesn't|does not|no need|no|not|without|never")
POSITIVE = r"needs?|wants?|requires?|required|include|add|with"
DATE = (r"\d|\b(jan|feb|march|april|may|june|july|aug|sept?|oct|nov|dec)[a-z]*\b"
        r"|\b(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b")


def normalise(text):
    low = text.lower().replace("’", "'")
    for word, digit in NUMBERS.items():
        low = re.sub(rf"\b{word}(?=[\s-]pages?\b)", digit, low)
    return re.sub(r"(\d+)-(?=pages?\b)", r"\1 ", low)


def split_clauses(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+|;|\bbut\b", text)
    return [p.strip() for p in parts if p.strip()]


def get_status(word, clause):
    clause = re.sub(r"\b(don't|dont|do not) forget\b", "include", clause)
    clause = re.sub(r"\b(no rush|no problem|no worries|not only)\b", "", clause)
    if re.search(HEDGE, clause):
        return "unclear"
    match = re.search(rf"\b{word}\b", clause)
    before = clause[:match.start()]
    after = clause[match.end():]
    if re.match(r"(\s+page)?\s+(is |are )?not (needed|required|necessary)", after):
        return "excluded"
    cues = list(re.finditer(rf"\b(?:(?P<neg>{NEGATIVE})|{POSITIVE})\b", before))
    if cues and cues[-1].group("neg"):
        # "I don't have a logo" does not say whether one is wanted
        return "unclear" if re.match(r"\s+have\b", before[cues[-1].end():]) else "excluded"
    return "unclear" if word in VAGUE else "confirmed"


def find_items(text):
    items = []
    for clause in split_clauses(text):
        low = normalise(clause)
        for topic, words in TOPICS.items():
            for word in words:
                if not re.search(rf"\b{word}\b", low):
                    continue
                value = word
                status = get_status(word, low)
                if topic == "pages":
                    count = re.search(rf"(\d+)\s*{word}\b", low)
                    if count:
                        value = f"{count.group(1)} {word}"
                    elif status == "confirmed":
                        status = "unclear"
                items.append({"topic": topic, "status": status,
                              "value": value, "quote": clause})
    return items


def find_conflicts(text, items):
    warnings = []
    counts = sorted(set(re.findall(r"(\d+)\s*pages?\b", normalise(text))), key=int)
    if len(counts) > 1:
        for item in items:
            if item["topic"] == "pages":
                item["status"] = "unclear"
        warnings.append(f"Different page counts found: {', '.join(counts)}. Please confirm.")
    wanted = {i["value"] for i in items if i["topic"] == "features" and i["status"] == "confirmed"}
    unwanted = {i["value"] for i in items if i["topic"] == "features" and i["status"] == "excluded"}
    for value in sorted(wanted & unwanted):
        for item in items:
            if item["value"] == value:
                item["status"] = "unclear"
        warnings.append(f"The request both asks for and rejects {value}. Please confirm.")
    return warnings


def answer_status(topic, answer):
    low = normalise(answer).strip()
    if re.search(UNSURE, low) or any(re.search(rf"\b{w}\b", low) for w in VAGUE):
        return "unclear"
    if re.search(r"^(no|none)\b|\b(not needed|no need)\b", low):
        return "excluded" if topic in ("features", "content") else "unclear"
    if topic == "pages" and not re.search(r"^\d+(\s*pages?)?\.?$|\b(home|about|contact)\b", low):
        return "unclear"
    if topic == "deadline" and not re.search(DATE, low):
        return "unclear"
    return "confirmed"


def apply_answers(items, warnings, answers):
    for topic, answer in answers.items():
        status = answer_status(topic, answer)
        items = [i for i in items
                 if not (i["topic"] == topic and i["status"] in ("unclear", "missing"))]
        items.append({"topic": topic, "status": status, "value": answer,
                      "quote": answer, "source": "client_answer"})
        if topic == "pages" and status == "confirmed":
            warnings = [w for w in warnings if not w.startswith("Different page counts")]
    return items, warnings


def analyze(text, answers=None):
    items = find_items(text)
    warnings = find_conflicts(text, items)
    if answers:
        items, warnings = apply_answers(items, warnings, answers)

    found = [item["topic"] for item in items]
    for topic in TOPICS:
        if topic not in found:
            items.append({"topic": topic, "status": "missing",
                          "value": None, "quote": None})

    open_topics = [i["topic"] for i in items if i["status"] in ("unclear", "missing")]
    questions = [{"topic": t, "question": q}
                 for t, q in QUESTIONS.items() if t in open_topics]
    return {"items": items, "questions": questions, "warnings": warnings}
