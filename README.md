# Lets-Build-A-Resume

Two Claude skills for honest, checkable resumes, sharing one fact file:

- **review-my-resume**: reads an existing resume, checks it against your fact file, and flags or
  fixes what's missing, wrong, unsupported, or hard for applicant tracking systems to parse.
- **create-my-resume**: interviews you, builds your fact file, then writes a resume from it.

## The rules both skills follow

1. **No invented facts.** Every line traces to the fact file; numbers only when you supplied them.
2. **Ask, don't fill.** Missing dates or results become questions, not guesses.
3. **Show, don't hide.** An expired cert stays, with its expiry date.
4. **Parseable by default.** One column, standard headings, no text in tables or graphics.
5. **Tailor without stretching.** A posting's wording is used only where true; keywords with
   no matching fact are flagged.
6. **Show its work.** Every change is listed with the reason.

## How the checking works

Your facts live in a YAML file (format: [shared/fact-file.md](shared/fact-file.md)). Each resume
line carries a hidden tag naming the facts it used. `shared/check_resume.py` flags untagged
bullets, numbers not in the cited facts, and mismatched dates.

**What this proves:** the resume is consistent with the fact file. **What it doesn't prove:**
that the fact file is true. That part is on you; the `source` field on each fact (review, pay
stub, memory) is there to help you judge.

## Layout

```
skills/review-my-resume/   SKILL.md; scripts/ and references/ symlink into shared/
skills/create-my-resume/   same
shared/                    fact file format, the checker, and make_pdf.py (the single copy)
tests/                     fictional samples only, plus the checker's tests
resumes/                   your resumes: originals, fact files, and all output (git-ignored)
```

## Install

### 1. Prerequisites

- [Claude Code](https://claude.com/claude-code)
- Python 3 with PyYAML (for the checker)
- `pandoc` (for the Word copy and the PDF)
- Google Chrome, Chromium, or Microsoft Edge (for the PDF; it prints the page headlessly)

On macOS with Homebrew: `brew install pandoc`.

### 2. Get the repo and set up Python

```bash
git clone <this repo's URL> Lets-Build-A-Resume
cd Lets-Build-A-Resume
python3 -m venv .venv && .venv/bin/pip install pyyaml
.venv/bin/python tests/test_check_resume.py        # prints "ok"
```

The skills run `python3 scripts/check_resume.py`. If your system `python3` doesn't have
PyYAML, either `python3 -m pip install pyyaml` or tell Claude to use `.venv/bin/python`.

### 3. Install the skills into Claude Code

From the repo folder, link (don't copy) each skill into your Claude Code skills folder.
Linking keeps their `scripts/` and `references/` pointing at the single copy in `shared/`.

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/review-my-resume" ~/.claude/skills/review-my-resume
ln -s "$PWD/skills/create-my-resume" ~/.claude/skills/create-my-resume
```

Start a new Claude Code session so it picks them up. Because they're links, later edits
to the repo (`git pull`) take effect in the next session with nothing to reinstall.

### 4. Run them

Start Claude Code from the repo folder, so output lands in `resumes/<name>/` (git-ignored),
then type the skill name followed by your request:

```
/review-my-resume resumes/jordan/old-resume.pdf
/review-my-resume tailor resumes/jordan/Jordan-Rivera-Resume.md to this posting: <paste it>
/create-my-resume I want to apply for this job: <paste the posting>
```

Or just ask in plain words ("review my resume", "help me write a resume for this job") and
Claude picks the skill from its description.

Each run leaves, in `resumes/<name>/`: `facts.yaml` plus a resume and notes named after the
person (and the employer, when tailored to a posting):

```
Jordan-Rivera-Resume.pdf          one page, text-based
Jordan-Rivera-Resume.docx
Jordan-Rivera-Resume.md
Jordan-Rivera-Resume.tagged.md    with fact tags, for the checker
Jordan-Rivera-Resume-Meridian-Health-Clinics.pdf   (and .docx/.md/.tagged.md) when tailored
Jordan-Rivera-Notes.md            what changed, open questions
Jordan-Rivera-Notes-Meridian-Health-Clinics.md     notes for the tailored version
Jordan-Rivera-Posting-Meridian-Health-Clinics.md   the posting it was tailored to
facts.yaml                        one per person, shared by every application
```

### Uninstall

```bash
rm ~/.claude/skills/review-my-resume ~/.claude/skills/create-my-resume
```

This removes only the links; the repo and your `resumes/` folder are untouched.

## Privacy

This is a public repo. Real names, contact details, employers, and resumes go only in
`resumes/`. Samples in `tests/` and `skills/*/evals/` are fictional.

## License

GPL-3.0, see [LICENSE](LICENSE).
