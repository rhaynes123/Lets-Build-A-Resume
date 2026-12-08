"""Run: .venv/bin/python -m pytest tests  (or plain: .venv/bin/python tests/test_check_resume.py)"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
import check_resume  # noqa: E402

S = ROOT / "tests" / "samples"


def test_good_resume_passes():
    problems, questions = check_resume.check(S / "facts.yaml", S / "resume-good.md")
    assert problems == [], problems
    assert len(questions) == 1


def test_bad_resume_flags_each_planted_error():
    problems, _ = check_resume.check(S / "facts.yaml", S / "resume-bad.md")
    text = "\n".join(problems)
    expected = [
        "number '6'",              # team of 6, fact says 4
        "number '99.9'",           # uptime not in fact file
        "says present/current but job-northwind ended 2022-08",
        "number '75'",             # 75% derived, not supplied
        "unknown fact id 'res-migration'",
        "bullet has no fact tag: - Mentored 3",
        "date 'Jun 2018'",         # cert earned May 2018
        "cites application answer 'ans-salary-2026-11'; those stay off the resume",
    ]
    for e in expected:
        assert e in text, f"missing {e!r} in:\n{text}"
    assert len(problems) == len(expected), text


def test_fact_file_validation():
    import tempfile
    p = Path(tempfile.mkdtemp()) / "bad_facts.yaml"
    p.write_text("facts:\n  - {id: a, kind: hobby, fact: x}\n  - {id: a, kind: job, fact: y, source: memory, start: 'March 2019'}\n")
    _, _, problems = check_resume.load_facts(p)
    text = "\n".join(problems)
    assert "kind must be one of" in text
    assert "fact a: missing source" in text
    assert "duplicate id" in text
    assert "start must be YYYY or YYYY-MM" in text


def test_answers_validated():
    import tempfile
    p = Path(tempfile.mkdtemp()) / "answers.yaml"
    p.write_text(
        "facts: []\n"
        "answers:\n"
        "  - {id: ok, question: Salary, answer: '$50,000', date: 2026-11-20, source: candidate}\n"
        "  - {id: guessed, question: Salary, answer: '$55,000', date: 2026-11-20, source: suggested}\n"
        "  - {id: undated, question: Availability, answer: Two weeks, source: candidate}\n"
    )
    facts, _, problems = check_resume.load_facts(p)
    text = "\n".join(problems)
    assert "answer guessed: source must be 'candidate'" in text
    assert "answer undated: date must be YYYY-MM-DD" in text
    assert len(problems) == 2, text
    assert facts["ok"]["kind"] == "answer"


def test_strip_removes_tags():
    assert check_resume.strip_tags("- Did it <!-- f: a b -->\n") == "- Did it\n"


def test_good_letter_passes():
    problems, _ = check_resume.check(S / "facts.yaml", S / "letter-good.md", letter=True)
    assert problems == [], problems


def test_bad_letter_flags_each_planted_error():
    problems, _ = check_resume.check(S / "facts.yaml", S / "letter-bad.md", letter=True)
    text = "\n".join(problems)
    expected = [
        "line 9: paragraph has no fact tag",  # admiration the candidate never said
        "number '6'",                         # team of 6, fact says 4
        "line 13: tagged none but contains a number",
    ]
    for e in expected:
        assert e in text, f"missing {e!r} in:\n{text}"
    assert len(problems) == len(expected), text


def test_resume_still_rejects_none_and_answers():
    import tempfile
    p = Path(tempfile.mkdtemp()) / "r.md"
    p.write_text("# X\n\n## Experience\n\n- Did a thing <!-- f: none -->\n- Why <!-- f: ans-why-meridian-2026-12 -->\n")
    problems, _ = check_resume.check(S / "facts.yaml", p)
    text = "\n".join(problems)
    assert "unknown fact id 'none'" in text
    assert "those stay off the resume" in text


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
