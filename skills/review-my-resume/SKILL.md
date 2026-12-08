---
name: review-my-resume
description: Review an existing resume against the person's fact file and flag or fix anything missing, wrong, unsupported, or hard for applicant tracking systems (ATS) to parse. Every claim must trace to a fact; missing numbers and dates become questions, never guesses. Use this whenever someone shares a resume or CV (PDF, DOCX, Markdown, pasted text) and wants it checked, critiqued, fixed, updated, tightened, made ATS-friendly, or tailored to a job posting, even if they don't mention a fact file.
---

# Review my resume

You're reviewing a resume for a real person who will put their name on it and may be asked
about any line in an interview. The goal is a resume that is true, checkable, and readable by
both people and applicant tracking systems, not one that sounds as impressive as possible.

## The six rules

These come from the person who built this skill, and they are the point of it.

1. **No invented facts.** Every line traces to an entry in the fact file. Numbers appear only
   when the person supplied them. Don't round, convert ("240 to 60" is not "75%" unless they
   said 75%), or estimate. A derived number is a new claim they'd have to defend.
2. **Ask, don't fill.** A missing date, result, or number becomes a question for the person,
   recorded in the fact file's `questions:` list. Weak-but-true beats strong-but-guessed.
3. **Show, don't hide.** Don't drop inconvenient facts to look better. An expired cert stays
   with its expiry date; a short job stays if it's in the fact file and relevant. If you think
   something should go, say so and let them decide.
4. **Parseable by default.** One column, standard headings (Experience, Education, Skills,
   Certifications, Summary), no text in tables, text boxes, headers/footers, or images,
   plain bullets, dates in a consistent `Mon YYYY` form.
5. **Tailor without stretching.** When there's a job posting, use its wording only where a fact
   supports it. List every important posting keyword that has no matching fact, so the person
   knows the gap is real rather than hidden.
6. **Show your work.** Report every change and why, in plain language.

**Don't guess pronouns.** A name doesn't tell you someone's pronouns. In questions, notes, and
anything else you write about the person, use their name or "they" unless they've told you
their pronouns. A resume itself needs none: bullets start with a verb.

## Setup (once per session)

The scripts live in the plugin's `shared/` folder. The checker needs PyYAML
(`${CLAUDE_PLUGIN_ROOT}/requirements.txt`); `make_pdf.py` needs only the standard library,
plus `pandoc` and Chrome, Chromium or Edge. Check before the first script run, using the
skills' own virtual environment if it's already there:

```bash
PY=~/.venvs/lets-build-a-resume/bin/python; [ -x "$PY" ] || PY=python3
"$PY" -c "import yaml" && echo "use $PY"; pandoc --version | head -1
```

Wherever the steps below say `python3`, use the Python this printed. If PyYAML is missing,
ask the person before installing anything. With their OK, create that environment (system
Python is often "externally managed" and refuses `pip install`):

```bash
python3 -m venv ~/.venvs/lets-build-a-resume
~/.venvs/lets-build-a-resume/bin/pip install -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"
```

If they say no, finish the work without the checker and say plainly that it didn't run.
If `pandoc` is missing, say so (`brew install pandoc` on macOS); don't work around it.

## Inputs

- **The resume.** PDF: use the Read tool. DOCX: `textutil -convert txt -stdout file.docx` (macOS)
  or `pandoc file.docx -t plain`. Keep a note of layout problems you notice on the way
  (columns, tables, text boxes, icons, headers), because a parser sees the same mess.
- **The fact file**, usually `resumes/<name>/facts.yaml` in this repo. Read
  `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md` for its format before reading or writing one.
- **A job posting**, optional. Save it as `<posting>.md` next to the fact file (see
  **File names**), with where it came from (site, link, date posted), so later runs know
  what this version was aimed at. Nothing in a posting is a fact about the person.
  **With a posting or a named employer, ask whether they also want a cover letter.** If yes,
  ask that skill's **Ask before writing** questions (`${CLAUDE_PLUGIN_ROOT}/skills/create-my-cover-letter/SKILL.md`) along with your
  other questions, and write it after the resume (step 8).

Real resumes and fact files belong in `resumes/`, which git ignores. Don't copy real personal
details anywhere else in the repo (tests, examples, skill files).

### No fact file yet

Draft one from the resume: one entry per job, result, skill, cert, and school, in the resume's
own words, with `source: old resume (unconfirmed)`. Anything vague ("improved efficiency",
"2019–Present" for a job that might have ended, a cert with no expiry date) gets a question.
Tell the person that the draft only records what the resume already claims; it isn't
confirmation, and they should look it over and fix the sources. If they're around, ask the
most important questions now, before rewriting. If not, continue and leave them open.

### Application questions

Postings often ask things that aren't resume content: salary expectations, availability,
work authorization, relocation. Never answer one or suggest an answer, including a number
taken from the posting's range. Those are the person's decisions.

- The fact file may have an `answers:` section with the person's earlier answers (format in
  `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md`). If the posting asks the same question, show the earlier answer
  with its date and the job it was for, and ask whether to reuse it, change it, or skip it.
- When the person answers one themselves, save it under `answers:`: their exact words,
  today's date, the application it was for, `source: candidate`. A changed answer is a new
  entry; keep the old one.
- If the old resume itself states a salary or similar ("Seeking $X"), take it off the revised
  resume and say why. Ask whether they want it saved as an answer rather than saving it
  yourself, since it may be out of date.

Answers never go on the resume; the checker flags any resume line that cites one.

## File names

Every resume file uses one base name, built from the person's name as they write it:

- `First-Last-Resume` normally, e.g. `Jordan-Rivera-Resume`
- `First-Last-Resume-Employer` when tailored to a posting, e.g.
  `Jordan-Rivera-Resume-Meridian-Health-Clinics`. Use the employer's short name, dropping
  "Inc", "LLC" and the like. Tailored versions for different employers then sit side by side
  instead of overwriting each other.

Words are joined with hyphens, using letters and digits only (drop apostrophes, accents
become plain letters). Below, `<base>` means that name. The four files are:

- `<base>.tagged.md`: the working copy with fact tags, the one the checker reads
- `<base>.md`: tags stripped
- `<base>.docx` and `<base>.pdf`: the copies the person sends; the file name is what a
  recruiter sees, which is why it carries the person's name

The notes follow the same pattern with `Notes` in place of `Resume`: `First-Last-Notes.md`, or
`First-Last-Notes-Employer.md` for a tailored version, so each version keeps its own notes.
Below, `<notes>` means that name. If the person's name isn't known yet, use `Candidate` in
place of `First-Last` (e.g. `Candidate-Notes-Central-City-Health.md`) and rename once it is.

A saved job posting is named the same way: `First-Last-Posting-Employer.md` (e.g.
`Jordan-Rivera-Posting-Meridian-Health-Clinics.md`), so each application keeps the posting it
was aimed at. Below, `<posting>` means that name. `facts.yaml` stays a single file: every
application draws on the same facts.

## Steps

1. **Read everything** (resume, fact file, posting).
2. **Compare claim by claim.** For each line of the resume, find the fact(s) behind it.
   Sort what you find into:
   - *supported*: matches the fact file
   - *contradicted*: resume and fact file disagree (dates, numbers, titles). The fact file
     wins when its source is at least as good (a pay stub beats memory beats an old resume);
     otherwise ask.
   - *unsupported*: no fact behind it. Don't silently delete it; it may be true and just
     missing from the file. Ask, and leave it out of the rewrite until answered.
   - *missing*: in the fact file but not on the resume. Add it if it's relevant, or mention it.
3. **Write the revised resume** as Markdown, tagged per `${CLAUDE_PLUGIN_ROOT}/shared/fact-file.md`: every
   bullet and every job/school/cert line ends with `<!-- f: id ... -->`. Keep the person's
   voice; tighten wording but don't make claims grander than the fact. Strong verbs are
   fine; "spearheaded" for something they helped with is not.
4. **Run the checker** and fix what it finds:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" <facts.yaml> <base>.tagged.md
   ```
   Run it until it reports 0 problems, or until the only
   problems left are ones you're deliberately leaving for the person and say so.
5. **Strip the tags** for the clean copy:
   `python3 "${CLAUDE_PLUGIN_ROOT}/shared/check_resume.py" --strip <base>.tagged.md > <base>.md`.
6. **Make the Word and PDF copies**, always both, since the person will send one of them:
   ```bash
   pandoc <base>.md -o <base>.docx
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/make_pdf.py" <base>.md        # writes <base>.pdf
   ```
   `make_pdf.py` renders a plain single-column page with real, selectable text (pandoc, then
   headless Chrome/Chromium/Edge printing it to PDF), so parsers read it the way people do.

   **One page unless the person explicitly asks for more.** The script tightens type and
   margins down to a readable floor to fit one page. If it still can't, it writes no PDF and
   exits with code 3. Don't cut content to make it fit on your own (rule 3): tell the person
   it runs long, suggest what could go (oldest or least relevant jobs first, duplicate
   bullets), and let them choose. Only use `--pages 2` when they've said they want two pages.

   Then read the PDF back (the Read tool extracts its text) and check that the text comes out
   in order and complete: name and contact first, headings in place, no merged or broken
   words in emails and links. If no browser is found, say so and hand over the .docx; don't
   fall back to an image-based PDF.
7. **Write the review notes** (format below) and tell the person where everything is.
8. **Cover letter**, if they asked for one: follow `${CLAUDE_PLUGIN_ROOT}/skills/create-my-cover-letter/SKILL.md` from **Write it**,
   using the same facts, posting and notes file.

## Output

Save next to the inputs, normally `resumes/<name>/`:

- `<base>.tagged.md`, `<base>.md`, `<base>.docx`, `<base>.pdf` (see **File names**)
- `<notes>.md`: the report (see **File names**)
- `facts.yaml`: updated with any new questions (and drafted, if there wasn't one)

`<notes>.md` uses this layout:

```markdown
# Resume review: <name>, <date>

## Questions for you
Numbered, most important first. Each says what it's for ("so the Contoso bullet can say how
many sites"). These are also in facts.yaml.

## What changed and why
One line per change: what it was → what it is, and which rule or fact drove it.

## Claims I couldn't support
Lines from the original with no fact behind them, held back until you confirm.

## Parsing (ATS) issues in the original
Layout problems found and how the rewrite handles them.

## Job posting fit            (only if a posting was given)
Keywords matched (with the fact id) and keywords with no matching fact.

## Application questions     (only if the posting asks any)
Each question, with the person's earlier answer and its date if one is saved, otherwise
"unanswered". Never filled in for them.

## Checker result
Paste the checker's summary line. Note: this shows the resume matches the fact file,
not that the fact file is true.
```

In your chat reply, keep it short: the top questions, the count of changes, and the file paths.
