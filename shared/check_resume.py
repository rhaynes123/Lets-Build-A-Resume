#!/usr/bin/env python3
"""Check a tagged Markdown resume or cover letter against a YAML fact file.

Proves consistency with the fact file, not truth. See shared/fact-file.md.

    python check_resume.py facts.yaml First-Last-Resume.tagged.md               # exit 1 on problems
    python check_resume.py --letter facts.yaml First-Last-Cover-Letter.tagged.md
    python check_resume.py --strip First-Last-Resume.tagged.md                  # print without fact tags

Exit codes: 0 clean, 1 problems found, 2 usage, 4 PyYAML missing (the message says how to install it).
"""
import os
import re
import sys
from pathlib import Path

VENV = Path.home() / ".venvs" / "lets-build-a-resume"
REQUIREMENTS = Path(__file__).resolve().parent.parent / "requirements.txt"

KINDS = {"job", "result", "skill", "cert", "school"}
DATE_FIELDS = ("start", "end", "date", "expires")
MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}

TAG = re.compile(r"<!--\s*f:\s*(.*?)\s*-->")
BULLET = re.compile(r"^\s*[-*+]\s")
MONTH_YEAR = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+((?:19|20)\d\d)\b", re.I)
ISO_MONTH = re.compile(r"\b((?:19|20)\d\d)-(0[1-9]|1[0-2])\b")
YEAR = re.compile(r"\b(?:19|20)\d\d\b")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
PRESENT = re.compile(r"\b(present|current|now)\b", re.I)
SALUTATION = re.compile(r"^\s*dear\b", re.I)


def norm_num(s):
    # ponytail: "1,200" and "1200" match; "1.2M" vs "1,200,000" does not. Keep units in the fact's own form.
    return s.replace(",", "").rstrip(".").lstrip("0") or "0"


def entry_dates(entry):
    """All dates on an entry as 'YYYY' or 'YYYY-MM' strings."""
    out = set()
    for f in DATE_FIELDS:
        v = entry.get(f)
        if v is not None:
            out.add(str(v).strip())
    return out


def ensure_yaml():
    """Use the skills' venv when this Python lacks PyYAML; otherwise explain and exit 4."""
    try:
        import yaml  # noqa: F401
        return
    except ImportError:
        pass
    venv_py = VENV / "bin" / "python"
    if venv_py.exists() and not os.environ.get("LETS_BUILD_A_RESUME_REEXEC"):
        os.environ["LETS_BUILD_A_RESUME_REEXEC"] = "1"
        os.execv(venv_py, [str(venv_py), *sys.argv])
    print("PyYAML is missing. Ask the person before installing anything. With their OK, run:\n"
          f"  python3 -m venv {VENV}\n"
          f"  {VENV}/bin/pip install -r {REQUIREMENTS}\n"
          "Then run this command again unchanged; it uses that environment by itself.", file=sys.stderr)
    sys.exit(4)


def load_facts(path):
    import yaml
    with open(path) as fh:
        data = yaml.safe_load(fh) or {}
    facts = data.get("facts") or []
    problems = []
    by_id = {}
    for i, e in enumerate(facts):
        where = f"fact #{i + 1}"
        if not isinstance(e, dict) or not e.get("id"):
            problems.append(f"{where}: missing id")
            continue
        eid = str(e["id"])
        where = f"fact {eid}"
        if eid in by_id:
            problems.append(f"{where}: duplicate id")
        if e.get("kind") not in KINDS:
            problems.append(f"{where}: kind must be one of {sorted(KINDS)}, got {e.get('kind')!r}")
        for field in ("fact", "source"):
            if not str(e.get(field) or "").strip():
                problems.append(f"{where}: missing {field}")
        for f in DATE_FIELDS:
            v = e.get(f)
            if v is not None and not re.fullmatch(r"(19|20)\d\d(-(0[1-9]|1[0-2]))?", str(v)):
                problems.append(f"{where}: {f} must be YYYY or YYYY-MM, got {v!r}")
        by_id[eid] = e

    # Application answers (salary, availability...): the candidate's own words, kept for reuse
    # on later applications. They live in the same id space so a resume tag citing one is caught.
    for i, a in enumerate(data.get("answers") or []):
        where = f"answer #{i + 1}"
        if not isinstance(a, dict) or not a.get("id"):
            problems.append(f"{where}: missing id")
            continue
        aid = str(a["id"])
        where = f"answer {aid}"
        if aid in by_id:
            problems.append(f"{where}: duplicate id")
        for field in ("question", "answer"):
            if not str(a.get(field) or "").strip():
                problems.append(f"{where}: missing {field}")
        if not re.fullmatch(r"(19|20)\d\d-(0[1-9]|1[0-2])(-\d\d)?", str(a.get("date") or "")):
            problems.append(f"{where}: date must be YYYY-MM-DD (when the candidate gave it), got {a.get('date')!r}")
        if a.get("source") != "candidate":
            problems.append(f"{where}: source must be 'candidate'; only the candidate's own answer is recorded, got {a.get('source')!r}")
        by_id[aid] = {**a, "kind": "answer"}
    return by_id, data.get("questions") or [], problems


def check_line(text, ids, facts, letter=False):
    """Problems for one line (tag already removed) citing ids. A letter may cite answers."""
    problems = []
    if not letter:
        problems += [f"cites application answer {i!r}; those stay off the resume"
                     for i in ids if facts.get(i, {}).get("kind") == "answer"]
    cited = [facts[i] for i in ids if i in facts and (letter or facts[i].get("kind") != "answer")]
    problems += [f"cites unknown fact id {i!r}" for i in ids if i not in facts]
    if not cited:
        return problems

    fact_text = " ".join(str(e.get("fact", "")) for e in cited)
    dates = set().union(*(entry_dates(e) for e in cited))
    years = {d[:4] for d in dates} | set(YEAR.findall(fact_text))
    allowed_nums = {norm_num(n) for n in NUMBER.findall(fact_text)}

    rest = text
    for m in MONTH_YEAR.finditer(text):
        d = f"{m.group(2)}-{MONTHS[m.group(1).lower()[:3]]:02d}"
        if d not in dates:
            problems.append(f"date {m.group(0)!r} not in cited entries (they have {sorted(dates) or 'no dates'})")
    rest = MONTH_YEAR.sub(" ", rest)
    for m in ISO_MONTH.finditer(rest):
        if m.group(0) not in dates:
            problems.append(f"date {m.group(0)!r} not in cited entries (they have {sorted(dates) or 'no dates'})")
    rest = ISO_MONTH.sub(" ", rest)
    for y in YEAR.findall(rest):
        if y not in years:
            problems.append(f"year {y} not in cited entries")
    rest = YEAR.sub(" ", rest)
    for n in NUMBER.findall(rest):
        if norm_num(n) not in allowed_nums:
            problems.append(f"number {n!r} not in cited entries")

    if PRESENT.search(text):
        for e in cited:
            if e.get("kind") in ("job", "school") and e.get("end") is not None:
                problems.append(f"says present/current but {e['id']} ended {e['end']}")
    return problems


def check(facts_path, doc_path, letter=False):
    """A resume's body starts at the first ## heading; a letter's at the "Dear ..." line."""
    facts, questions, problems = load_facts(facts_path)
    with open(doc_path) as fh:
        lines = fh.read().splitlines()
    in_body = False
    for n, raw in enumerate(lines, 1):
        level = len(raw) - len(raw.lstrip("#"))
        if letter:
            in_body = in_body or bool(SALUTATION.match(raw))
        elif level in (1, 2):  # name and section headings; ### job headings get checked like any line
            in_body = in_body or level == 2
            continue
        if not in_body or not raw.strip():
            continue
        tag = TAG.search(raw)
        text = TAG.sub("", raw).strip()
        if not tag:
            if BULLET.match(raw):
                problems.append(f"line {n}: bullet has no fact tag: {text}")
            elif NUMBER.search(text):
                problems.append(f"line {n}: untagged line contains a number: {text}")
            # ponytail: up to 4 words is a salutation, sign-off or name; longer lines in a letter make claims
            elif letter and len(text.split()) > 4:
                problems.append(f"line {n}: paragraph has no fact tag (use f: none if it claims nothing): {text}")
            continue
        ids = [i for i in re.split(r"[\s,]+", tag.group(1)) if i]
        if letter and ids == ["none"]:
            if NUMBER.search(text):
                problems.append(f"line {n}: tagged none but contains a number: {text}")
            continue
        if not ids:
            problems.append(f"line {n}: empty fact tag")
        problems += [f"line {n}: {p}" for p in check_line(text, ids, facts, letter)]
    if not in_body:
        anchor = "'Dear' line" if letter else "'## ' section heading"
        problems.append(f"no {anchor} found, so nothing below the header was checked")
    return problems, questions


def strip_tags(text):
    return re.sub(r"[ \t]*" + TAG.pattern, "", text)


def main(argv):
    if len(argv) == 2 and argv[0] == "--strip":
        with open(argv[1]) as fh:
            sys.stdout.write(strip_tags(fh.read()))
        return 0
    letter = argv[:1] == ["--letter"]
    argv = argv[letter:]
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    ensure_yaml()
    problems, questions = check(*argv, letter=letter)
    for p in problems:
        print(f"PROBLEM  {p}")
    for q in questions:
        about = f" [{q.get('about')}]" if isinstance(q, dict) and q.get("about") else ""
        ask = q.get("ask") if isinstance(q, dict) else q
        print(f"QUESTION{about} {ask}")
    print(f"\n{len(problems)} problem(s), {len(questions)} open question(s). "
          "This checks consistency with the fact file, not whether the fact file is true.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
