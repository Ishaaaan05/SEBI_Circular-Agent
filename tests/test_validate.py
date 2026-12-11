from app.agent.graph import validate, route


def state(text, **ex):
    base = {"topic": "REITs & InvITs", "summary": "SEBI changed the framework.", "applies_to": "All REITs",
            "effective_date": None, "deadline": None}
    base.update(ex)
    return {"text": text, "extraction": base}


def test_effective_date_kept_when_text_says_so():
    s = state("4. This circular shall come into force with immediate effect.", effective_date="with immediate effect")
    assert validate(s)["extraction"]["effective_date"] == "with immediate effect"


def test_issue_date_is_not_accepted_as_effective_date():
    # the date appears only in the circular header, with no 'force/effect' wording near it
    s = state("CIRCULAR HO/19/34 December 03, 2026 To, All Stock Exchanges Dear Sir / Madam, Subject: Review",
              effective_date="December 03, 2026")
    assert validate(s)["extraction"]["effective_date"] is None


def test_date_not_present_in_text_is_removed():
    s = state("This circular comes into force on 1 April.", effective_date="January 01, 2030")
    assert validate(s)["extraction"]["effective_date"] is None


def test_deadline_kept_with_cue_words():
    s = state("Stock exchanges shall comply within 3 months from the date of issuance of this circular i.e by March 01, 2027.",
              deadline="by March 01, 2027")
    assert validate(s)["extraction"]["deadline"] == "by March 01, 2027"


def test_invalid_topic_fails_validation():
    s = state("text", topic="Weather")
    assert validate(s)["extraction"] is None


def test_missing_summary_fails_validation():
    s = state("text", summary="   ")
    assert validate(s)["extraction"] is None


def test_nothing_to_validate():
    assert validate({"text": "x", "extraction": None}) == {}


def test_route_retries_once_then_gives_up():
    assert route({"extraction": {"summary": "ok"}}) == "related"
    assert route({"extraction": None, "attempts": 1}) == "extract"
    assert route({"extraction": None, "attempts": 2}) == "render"