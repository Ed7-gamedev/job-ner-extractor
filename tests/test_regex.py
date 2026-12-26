from src.regex.engine import RegexEngine


def test_salary_extraction_and_normalization():
    engine = RegexEngine()
    ents = engine.extract("Compensation: $5,000 per month plus benefits.")
    salaries = [e for e in ents if e.label == "SALARY"]
    assert len(salaries) == 1
    assert salaries[0].normalized["value"] == 5000
    assert salaries[0].normalized["currency"] == "USD"
    assert salaries[0].normalized["period"] == "MONTH"
    assert salaries[0].confidence == 1.0


def test_experience_contact_and_date_extraction():
    text = (
        "Requires 5+ years of experience. "
        "Apply at jobs@example.com or +351 912345678 before January 2026."
    )
    engine = RegexEngine()
    ents = engine.extract(text)
    by_label = {e.label: e for e in ents}

    assert "EXPERIENCE" in by_label
    assert by_label["EXPERIENCE"].normalized["value"] == 5
    assert by_label["EMAIL"].normalized == "jobs@example.com"
    assert by_label["PHONE"].text == "+351 912345678"
    assert by_label["DATE"].text == "January 2026"
