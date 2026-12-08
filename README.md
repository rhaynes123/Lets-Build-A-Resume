# Lets-Build-A-Resume

Three Claude skills for honest, checkable resumes and cover letters, sharing one fact file:

- **review-my-resume**: reads an existing resume, checks it against your fact file, and flags or
  fixes what's missing, wrong, unsupported, or hard for applicant tracking systems to parse.
- **create-my-resume**: interviews you, builds your fact file, then writes a resume from it.
- **create-my-cover-letter**: writes a cover letter for one posting from the same facts, plus
  your own reason for wanting the job. Both resume skills offer it when there's a posting.

## The rules every skill follows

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
.claude-plugin/            plugin.json and marketplace.json (this repo is both)
skills/review-my-resume/   SKILL.md
skills/create-my-resume/   SKILL.md
skills/create-my-cover-letter/  SKILL.md
shared/                    fact file format, the checker, and make_pdf.py, used by both
                           skills through ${CLAUDE_PLUGIN_ROOT}/shared/
requirements.txt           Python dependencies (PyYAML)
evals/                     skill test cases, run with `claude plugin eval .`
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

### 2. Install the plugin

In Claude Code:

```
/plugin marketplace add rhaynes123/Lets-Build-A-Resume
/plugin install lets-build-a-resume@lets-build-a-resume
```

The skills show up as `lets-build-a-resume:review-my-resume`,
`lets-build-a-resume:create-my-resume` and `lets-build-a-resume:create-my-cover-letter`. They find their scripts through
`${CLAUDE_PLUGIN_ROOT}`, so they work wherever Claude Code puts the plugin.

### 3. Python dependencies

The checker needs PyYAML (listed in `requirements.txt`). The skills check for it on first use
and, with your OK, install it into `~/.venvs/lets-build-a-resume`. To do it yourself:

```bash
python3 -m venv ~/.venvs/lets-build-a-resume
~/.venvs/lets-build-a-resume/bin/pip install -r requirements.txt   # from a clone of this repo
```

### Working on the plugin itself

```bash
git clone https://github.com/rhaynes123/Lets-Build-A-Resume.git
cd Lets-Build-A-Resume
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tests/test_check_resume.py        # checker tests, prints "ok"
claude plugin validate .                           # manifest and skill checks
claude --plugin-dir .                              # try the skills without installing
claude plugin eval . --scaffold                    # run the skill test cases in evals/
```

### 4. Run them

Start Claude Code in the folder where you keep your resumes; output lands in
`resumes/<name>/` under it (in a clone of this repo that folder is git-ignored). Then type the
skill name followed by your request:

```
/lets-build-a-resume:review-my-resume resumes/jordan/old-resume.pdf
/lets-build-a-resume:review-my-resume tailor resumes/jordan/Jordan-Rivera-Resume.md to this posting: <paste it>
/lets-build-a-resume:create-my-resume I want to apply for this job: <paste the posting>
/lets-build-a-resume:create-my-cover-letter for resumes/jordan/Jordan-Rivera-Posting-Meridian-Health-Clinics.md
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
Jordan-Rivera-Cover-Letter-Meridian-Health-Clinics.pdf   (and .docx/.md/.tagged.md) if you asked for one
facts.yaml                        one per person, shared by every application
```

### Uninstall

```
/plugin uninstall lets-build-a-resume@lets-build-a-resume
```

Your `resumes/` folder is untouched.

## Privacy

This is a public repo. Real names, contact details, employers, and resumes go only in
`resumes/`. Samples in `tests/` and `evals/` are fictional.

## License

GPL-3.0, see [LICENSE](LICENSE).
