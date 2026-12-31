import re

TOPICS = {
    "deliverable": ["website", "app", "poster"],
    "pages": ["page", "pages"],
    "features": ["login", "payment", "chat", "blog", "cart"],
    "content": ["content", "photos", "images", "logo"],
    "design": ["design", "colour", "color", "modern", "simple"],
    "deadline": ["deadline", "quickly", "asap", "urgent", "soon", "tomorrow", "friday", "days"],
}
VAGUE = ["modern", "simple", "quickly", "asap", "urgent", "soon"]
QUESTIONS = {
    "deliverable": "What exactly should we build?",
    "pages": "Which pages do you need?",
    "features": "Which features do you need?",
    "content": "Who will provide the text and images?",
    "design": "Can you share example designs or colours?",
    "deadline": "What exact date do you need it by?",
}


def split_clauses(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+|;|\bbut\b", text)
    return [p.strip() for p in parts if p.strip()]


def get_status(word, clause):
    before = clause.split(word)[0]
    if re.search(r"\b(don't|dont|do not|no need|without)\b", before):
        return "excluded"
    if re.search(rf"\b{word}\b (is )?not (needed|required)", clause):
        return "excluded"
    if word in VAGUE or re.search(r"\b(maybe|might|probably|if possible)\b", clause):
        return "unclear"
    return "confirmed"


def find_items(text):
    items = []
    for clause in split_clauses(text):
        low = clause.lower().replace("’", "'")
        for topic, words in TOPICS.items():
            for word in words:
                if re.search(rf"\b{word}\b", low):
                    value = word
                    count = re.search(rf"(\d+)\s*{word}\b", low)
                    if topic == "pages" and count:
                        value = f"{count.group(1)} {word}"
                    items.append({"topic": topic, "status": get_status(word, low),
                                  "value": value, "quote": clause})
    return items


def find_conflicts(text, items):
    counts = sorted(set(re.findall(r"(\d+)\s*pages?\b", text.lower())), key=int)
    if len(counts) < 2:
        return []
    for item in items:
        if item["topic"] == "pages":
            item["status"] = "unclear"
    return [f"Different page counts found: {', '.join(counts)}. Please confirm."]


def answer_status(answer):
    low = answer.lower().replace("’", "'").strip()
    if re.search(r"^(no|none)\b|\b(not needed|no need)\b", low):
        return "excluded"
    unsure = r"\b(maybe|might|probably|not sure|don't know|dont know|later)\b"
    if re.search(unsure, low) or any(re.search(rf"\b{w}\b", low) for w in VAGUE):
        return "unclear"
    return "confirmed"


def apply_answers(items, warnings, answers):
    for topic, answer in answers.items():
        status = answer_status(answer)
        items = [i for i in items
                 if not (i["topic"] == topic and i["status"] in ("unclear", "missing"))]
        items.append({"topic": topic, "status": status, "value": answer,
                      "quote": answer, "source": "client_answer"})
        if topic == "pages" and status == "confirmed":
            warnings = []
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
