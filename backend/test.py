from app import app

client = app.test_client()


def run(text, answers=None):
    body = {"text": text, "answers": answers or {}}
    return client.post("/api/analyze", json=body).get_json()


def status_of(data, word):
    for item in data["items"]:
        if item["value"] == word:
            return item["status"]
    return "not found"


def check(name, got, expected):
    print("PASS" if got == expected else "FAIL", name, "->", got)


data = run("Build a modern website quickly.")
check("website", status_of(data, "website"), "confirmed")
check("modern", status_of(data, "modern"), "unclear")
check("quickly", status_of(data, "quickly"), "unclear")
check("negation", status_of(run("We don't need login."), "login"), "excluded")
check("maybe", status_of(run("Maybe add a blog."), "blog"), "unclear")
check("later no", status_of(run("We need a website, no need chat."), "chat"), "excluded")
check("conflict", len(run("I need 3 pages. Make it 5 pages.")["warnings"]), 1)
answered = run("I need 3 pages. Make it 5 pages.", {"pages": "5 pages"})
check("answer fixes conflict", len(answered["warnings"]), 0)
check("vague answer", status_of(run("Build an app.", {"deadline": "soon"}), "soon"), "unclear")
check("empty text", run("").get("error") is not None, True)
check("bad answers", run("Build an app.", {"price": "10"}).get("error") is not None, True)

check("no login", status_of(run("No login."), "login"), "excluded")
check("not necessary", status_of(run("The blog is not necessary."), "blog"), "excluded")
check("not payment", status_of(run("We need login, not payment."), "payment"), "excluded")
check("need after no", status_of(run("We don't need login, we need payment."), "payment"), "confirmed")
check("negated list", status_of(run("We don't need login, payment or chat."), "chat"), "excluded")
check("don't forget", status_of(run("Don't forget the login page."), "login"), "confirmed")
check("number word", status_of(run("We need five pages."), "5 pages"), "confirmed")
check("bad date", status_of(run("Build a website.", {"deadline": "banana"}), "banana"), "unclear")
check("no idea", status_of(run("Build a website.", {"deadline": "No idea"}), "No idea"), "unclear")
check("good date", status_of(run("Build a website.", {"deadline": "15 March"}), "15 March"), "confirmed")
